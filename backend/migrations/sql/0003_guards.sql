CREATE FUNCTION check_parent_identity() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    CASE TG_TABLE_NAME
        WHEN 'rounds' THEN
            IF NEW.season_id<>OLD.season_id AND EXISTS (SELECT FROM sessions WHERE round_id=OLD.id) THEN
                RAISE EXCEPTION 'A round with sessions cannot move to another season' USING ERRCODE='55000';
            END IF;
        WHEN 'entries' THEN
            IF (NEW.season_id,NEW.constructor_id) IS DISTINCT FROM (OLD.season_id,OLD.constructor_id)
               AND EXISTS (SELECT FROM participations WHERE entry_id=OLD.id) THEN
                RAISE EXCEPTION 'An entry with appearances cannot change season or constructor' USING ERRCODE='55000';
            END IF;
        WHEN 'seasons' THEN
            IF NEW.rule_id<>OLD.rule_id AND EXISTS (
                SELECT FROM rounds r JOIN sessions s ON s.round_id=r.id
                WHERE r.season_id=OLD.id AND s.state='published'
            ) THEN
                RAISE EXCEPTION 'Scoring rules are fixed once a season has published protocols' USING ERRCODE='55000';
            END IF;
    END CASE;
    RETURN NEW;
END $$;
CREATE TRIGGER lock_used_round BEFORE UPDATE ON rounds FOR EACH ROW EXECUTE FUNCTION check_parent_identity();
CREATE TRIGGER lock_used_entry BEFORE UPDATE ON entries FOR EACH ROW EXECUTE FUNCTION check_parent_identity();
CREATE TRIGGER lock_used_rule BEFORE UPDATE ON seasons FOR EACH ROW EXECUTE FUNCTION check_parent_identity();

CREATE FUNCTION check_constructor_lineage() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.predecessor_id IS NULL THEN RETURN NEW; END IF;
    -- Predecessor edits are rare. Serialize competing links before traversing.
    PERFORM pg_advisory_xact_lock(hashtext('f1:constructor lineage'));
    IF EXISTS (
        WITH RECURSIVE ancestors(id) AS (
            SELECT NEW.predecessor_id
            UNION
            SELECT c.predecessor_id FROM constructors c JOIN ancestors a ON a.id=c.id
            WHERE c.predecessor_id IS NOT NULL
        ) SELECT FROM ancestors WHERE id=NEW.id
    ) THEN
        RAISE EXCEPTION 'The constructor predecessor chain contains a cycle' USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER guard_constructor_lineage BEFORE INSERT OR UPDATE OF predecessor_id ON constructors
FOR EACH ROW EXECUTE FUNCTION check_constructor_lineage();

-- This trigger runs with invoker privileges. Only the table owner *inside* a
-- SECURITY DEFINER operation can make changes to a published classification.
CREATE FUNCTION protocol_operation_allowed() RETURNS boolean LANGUAGE sql STABLE AS $$
    SELECT current_user = pg_get_userbyid(relowner)
       AND nullif(current_setting('f1.operation',true),'') IS NOT NULL
    FROM pg_class WHERE oid='public.sessions'::regclass
$$;
CREATE FUNCTION guard_session() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP='INSERT' THEN
        IF NEW.state<>'draft' OR NEW.managed THEN
            RAISE EXCEPTION 'A new session must be a draft' USING ERRCODE='55000';
        END IF;
        RETURN NEW;
    END IF;
    IF TG_OP='DELETE' THEN
        IF OLD.state='published' THEN
            RAISE EXCEPTION 'A published session cannot be removed' USING ERRCODE='55000';
        END IF;
        RETURN OLD;
    END IF;
    IF (NEW.round_id,NEW.kind) IS DISTINCT FROM (OLD.round_id,OLD.kind)
       AND EXISTS (SELECT FROM participations WHERE session_id=OLD.id) THEN
        RAISE EXCEPTION 'A populated session cannot change round or type' USING ERRCODE='55000';
    END IF;
    IF (OLD.state='published' OR NEW.state<>OLD.state OR NEW.managed<>OLD.managed)
       AND NOT protocol_operation_allowed() THEN
        RAISE EXCEPTION 'Use a championship operation for a published session' USING ERRCODE='55000';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER guard_session BEFORE INSERT OR UPDATE OR DELETE ON sessions
FOR EACH ROW EXECUTE FUNCTION guard_session();

CREATE FUNCTION guard_participation() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    session_key integer;
    protocol_state text;
    season_key integer;
    entry_season integer;
BEGIN
    session_key := CASE WHEN TG_OP='DELETE' THEN OLD.session_id ELSE NEW.session_id END;
    SELECT s.state,r.season_id INTO STRICT protocol_state,season_key
    FROM sessions s JOIN rounds r ON r.id=s.round_id WHERE s.id=session_key FOR UPDATE OF s;
    IF protocol_state='published' AND NOT protocol_operation_allowed() THEN
        RAISE EXCEPTION 'Use a championship operation for a published result' USING ERRCODE='55000';
    END IF;
    IF TG_OP='DELETE' THEN RETURN OLD; END IF;
    IF TG_OP='UPDATE' AND (NEW.session_id,NEW.driver_id,NEW.id) IS DISTINCT FROM
                          (OLD.session_id,OLD.driver_id,OLD.id) THEN
        RAISE EXCEPTION 'A participation has stable session and driver identifiers' USING ERRCODE='23514';
    END IF;
    SELECT season_id INTO STRICT entry_season FROM entries WHERE id=NEW.entry_id FOR SHARE;
    IF season_key<>entry_season THEN
        RAISE EXCEPTION 'Entry and session belong to different seasons' USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER guard_participation BEFORE INSERT OR UPDATE OR DELETE ON participations
FOR EACH ROW EXECUTE FUNCTION guard_participation();

CREATE FUNCTION guard_detail() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    participation_key integer;
    session_kind text;
    protocol_state text;
BEGIN
    participation_key := CASE WHEN TG_OP='DELETE' THEN OLD.participation_id ELSE NEW.participation_id END;
    IF TG_OP='UPDATE' AND NEW.participation_id<>OLD.participation_id THEN
        RAISE EXCEPTION 'A result cannot change participation' USING ERRCODE='23514';
    END IF;
    SELECT s.kind,s.state INTO session_kind,protocol_state FROM participations p
    JOIN sessions s ON s.id=p.session_id WHERE p.id=participation_key FOR UPDATE OF s;
    IF protocol_state='published' AND NOT protocol_operation_allowed() THEN
        RAISE EXCEPTION 'Use a championship operation for a published result' USING ERRCODE='55000';
    END IF;
    IF TG_OP='DELETE' THEN RETURN OLD; END IF;
    IF (session_kind='qualifying') <> (TG_TABLE_NAME='qualifying_results') THEN
        RAISE EXCEPTION 'Result type does not match the session' USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER guard_race BEFORE INSERT OR UPDATE OR DELETE ON race_results
FOR EACH ROW EXECUTE FUNCTION guard_detail();
CREATE TRIGGER guard_qualifying BEFORE INSERT OR UPDATE OR DELETE ON qualifying_results
FOR EACH ROW EXECUTE FUNCTION guard_detail();

CREATE FUNCTION audit_championship_change() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    old_row jsonb;
    new_row jsonb;
    row_key integer;
BEGIN
    IF TG_OP <> 'INSERT' THEN old_row := to_jsonb(OLD); END IF;
    IF TG_OP <> 'DELETE' THEN new_row := to_jsonb(NEW); END IF;
    IF new_row IS NOT DISTINCT FROM old_row THEN RETURN NULL; END IF;
    row_key := coalesce((coalesce(new_row,old_row)->>'id')::integer,
                       (coalesce(new_row,old_row)->>'participation_id')::integer);
    INSERT INTO audit_log (entity,entity_id,operation,actor,before_data,after_data)
    VALUES (TG_TABLE_NAME,row_key,coalesce(nullif(current_setting('f1.operation',true),''),TG_OP),
            coalesce(nullif(current_setting('f1.actor',true),''),session_user),old_row,new_row);
    RETURN NULL;
END $$;
ALTER FUNCTION audit_championship_change() SECURITY DEFINER SET search_path = pg_catalog, public, pg_temp;
CREATE TRIGGER audit_sessions AFTER INSERT OR UPDATE OR DELETE ON sessions
FOR EACH ROW EXECUTE FUNCTION audit_championship_change();
CREATE TRIGGER audit_participations AFTER INSERT OR UPDATE OR DELETE ON participations
FOR EACH ROW EXECUTE FUNCTION audit_championship_change();
CREATE TRIGGER audit_races AFTER INSERT OR UPDATE OR DELETE ON race_results
FOR EACH ROW EXECUTE FUNCTION audit_championship_change();
CREATE TRIGGER audit_qualifying AFTER INSERT OR UPDATE OR DELETE ON qualifying_results
FOR EACH ROW EXECUTE FUNCTION audit_championship_change();
