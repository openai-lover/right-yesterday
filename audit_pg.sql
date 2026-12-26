-- A separate local PostgreSQL projection of verified Meko conversations.
-- No sender is installed. A mock notice is an audit row, with no outside delivery.
CREATE TABLE evidence (
 batch text PRIMARY KEY CHECK (batch ~ '^[a-f0-9]{64}$'),
 source_id text UNIQUE NOT NULL,
 sources jsonb NOT NULL,
 trace jsonb NOT NULL CHECK(jsonb_typeof(trace)='array' AND jsonb_array_length(trace)>=10)
);
CREATE TABLE allowed (
 batch text REFERENCES evidence,
 decision text,
 PRIMARY KEY(batch,decision)
);
CREATE TABLE mock_notice (
 batch text,
 decision text,
 PRIMARY KEY(batch,decision),
 FOREIGN KEY(batch,decision) REFERENCES allowed(batch,decision)
);
CREATE FUNCTION frozen() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'audit rows are append-only'; END $$;
CREATE TRIGGER preserve_evidence BEFORE UPDATE OR DELETE ON evidence FOR EACH ROW EXECUTE FUNCTION frozen();
CREATE TRIGGER preserve_allowed BEFORE UPDATE OR DELETE ON allowed FOR EACH ROW EXECUTE FUNCTION frozen();
CREATE TRIGGER preserve_mock BEFORE UPDATE OR DELETE ON mock_notice FOR EACH ROW EXECUTE FUNCTION frozen();

-- Re-evaluate from raw approval dates in SQL, independently of the decision log.
CREATE VIEW as_of AS
WITH lines AS (
 SELECT batch, source, cutoff, o->>'id' AS po,
   o->>'block'='B' AND o->>'wing'='East' AND o->>'item'='Handle' AND coalesce(o->>'finish','')<>'Bronze' AS affected,
   coalesce(o->>'finish','') IN ('Bronze','Silver','Gold','Black') AS listed
 FROM (SELECT batch,sources AS source FROM evidence) s
 CROSS JOIN generate_series(2,4) cutoff CROSS JOIN LATERAL jsonb_array_elements(source->'orders') o
), received AS (
 SELECT batch,cutoff,po, d->>'doc' AS doc,d->>'use' AS purpose,
 (d->>'attached')::boolean AS signed, (d->>'effective')::int AS applies,
 max((d->>'effective')::int) over (partition by batch,cutoff,po) AS latest
 FROM lines CROSS JOIN LATERAL jsonb_array_elements(source->'docs') d
 WHERE affected AND d->>'order'=po AND (d->>'effective')::int<=2 AND (d->>'received')::int<=cutoff
), verified AS (
 SELECT batch,cutoff,po,purpose,doc,bool_or(signed) AS complete
 FROM received WHERE applies=latest GROUP BY batch,cutoff,po,purpose,doc
), consensus AS (
 SELECT batch,cutoff,po, count(distinct purpose) AS purposes, min(purpose) AS purpose,
 bool_and(complete) AS complete FROM verified GROUP BY batch,cutoff,po
)
SELECT l.batch,l.cutoff,l.po,CASE
 WHEN NOT affected THEN 'Keep'
 WHEN NOT l.listed THEN 'Verify'
 WHEN c.purposes IS DISTINCT FROM 1 OR NOT c.complete THEN 'Verify'
 WHEN c.purpose='Display' THEN 'Keep'
 WHEN c.purpose='Installation' THEN 'Hold'
 ELSE 'Verify' END AS status
FROM lines l LEFT JOIN consensus c USING (batch,cutoff,po);
CREATE VIEW traced AS
SELECT DISTINCT ON (batch,cutoff,(v->>'order')) batch,cutoff,v->>'order' AS po,
  v->>'id' AS decision, v->>'status' AS status, t->>'id' AS message
FROM evidence CROSS JOIN generate_series(2,4) cutoff
CROSS JOIN LATERAL jsonb_array_elements(trace) t
CROSS JOIN LATERAL (SELECT t->'value' AS v) AS data
WHERE (v->>'known')::int<=cutoff
ORDER BY batch,cutoff,(v->>'order'),(v->>'known')::int DESC;
CREATE VIEW comparison AS
SELECT coalesce(a.batch,b.batch) AS batch,coalesce(a.cutoff,b.cutoff) AS cutoff,coalesce(a.po,b.po) AS po,
a.status AS computed,b.status AS recorded,b.decision,b.message,
(a.status=b.status AND a.status IS NOT NULL AND b.status IS NOT NULL) AS matches
FROM as_of a FULL JOIN traced b USING(batch,cutoff,po);
CREATE FUNCTION open_checks(k text) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 IF (SELECT count(*) FROM comparison WHERE batch=k AND matches)<>51
    OR EXISTS(SELECT 1 FROM comparison WHERE batch=k AND NOT matches)
 THEN RAISE EXCEPTION 'source decision mismatch'; END IF;
 INSERT INTO allowed SELECT batch,decision FROM comparison
 WHERE batch=k AND cutoff=4 AND matches AND computed='Keep' ON CONFLICT DO NOTHING;
END $$;
CREATE FUNCTION guard_allowlist() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NOT EXISTS (SELECT 1 FROM comparison c WHERE c.batch=NEW.batch AND c.decision=NEW.decision
                AND c.cutoff=4 AND c.matches AND c.computed='Keep')
 THEN RAISE EXCEPTION 'missing verified release'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER allow_current BEFORE INSERT ON allowed FOR EACH ROW EXECUTE FUNCTION guard_allowlist();
