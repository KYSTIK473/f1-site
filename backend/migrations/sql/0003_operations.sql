CREATE FUNCTION start_protocol_operation(p_session integer,p_actor text,p_operation text)
RETURNS sessions LANGUAGE plpgsql AS $$
DECLARE
    locked sessions;
BEGIN
    IF nullif(btrim(p_actor),'') IS NULL THEN
        RAISE EXCEPTION 'An actor is required' USING ERRCODE='22023';
    END IF;
    SELECT * INTO STRICT locked FROM sessions WHERE id=p_session FOR UPDATE;
    PERFORM set_config('f1.actor',p_actor,true),set_config('f1.operation',p_operation,true);
    RETURN locked;
END $$;
CREATE FUNCTION finish_protocol_operation() RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    PERFORM set_config('f1.operation','',true),set_config('f1.actor','',true);
END $$;

CREATE FUNCTION write_detail(p_kind text,p_participation integer,p_values jsonb)
RETURNS void LANGUAGE plpgsql AS $$
DECLARE
    allowed text[];
    race_row race_results;
    quali_row qualifying_results;
BEGIN
    allowed := CASE WHEN p_kind='qualifying' THEN ARRAY['position','q1_ms','q2_ms','q3_ms']
                    ELSE ARRAY['position','grid','status','fastest_lap'] END;
    IF jsonb_typeof(p_values) IS DISTINCT FROM 'object' OR p_values - allowed <> '{}'::jsonb THEN
        RAISE EXCEPTION 'Result contains unsupported fields for this type of session' USING ERRCODE='22023';
    END IF;
    IF p_kind='qualifying' THEN
        SELECT * INTO quali_row FROM qualifying_results WHERE participation_id=p_participation;
        SELECT * INTO quali_row FROM jsonb_populate_record(quali_row,p_values);
        INSERT INTO qualifying_results (participation_id,position,q1_ms,q2_ms,q3_ms)
        VALUES (p_participation,quali_row.position,quali_row.q1_ms,quali_row.q2_ms,quali_row.q3_ms)
        ON CONFLICT (participation_id) DO UPDATE SET position=excluded.position,
            q1_ms=excluded.q1_ms,q2_ms=excluded.q2_ms,q3_ms=excluded.q3_ms;
    ELSE
        SELECT * INTO race_row FROM race_results WHERE participation_id=p_participation;
        SELECT * INTO race_row FROM jsonb_populate_record(race_row,p_values);
        INSERT INTO race_results (participation_id,grid,position,status,fastest_lap)
        VALUES (p_participation,race_row.grid,race_row.position,race_row.status,race_row.fastest_lap)
        ON CONFLICT (participation_id) DO UPDATE SET grid=excluded.grid,position=excluded.position,
            status=excluded.status,fastest_lap=excluded.fastest_lap;
    END IF;
END $$;

CREATE FUNCTION write_participation(p_protocol sessions,p_driver integer,p_entry integer,p_values jsonb)
RETURNS integer LANGUAGE plpgsql AS $$
DECLARE
    participation_key integer;
BEGIN
    INSERT INTO participations (session_id,driver_id,entry_id) VALUES (p_protocol.id,p_driver,p_entry)
    ON CONFLICT (session_id,driver_id) DO UPDATE SET entry_id=excluded.entry_id
    RETURNING id INTO participation_key;
    PERFORM write_detail(p_protocol.kind,participation_key,p_values);
    RETURN participation_key;
END $$;

CREATE FUNCTION put_result(p_session integer,p_driver integer,p_entry integer,p_values jsonb,p_actor text)
RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE
    locked sessions;
    participation_key integer;
BEGIN
    locked := start_protocol_operation(p_session,p_actor,'edit');
    IF locked.state<>'draft' THEN RAISE EXCEPTION 'Protocol is published' USING ERRCODE='55000'; END IF;
    participation_key := write_participation(locked,p_driver,p_entry,p_values);
    PERFORM finish_protocol_operation();
    RETURN participation_key;
END $$;
CREATE FUNCTION remove_result(p_session integer,p_participation integer,p_actor text)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE
    locked sessions;
BEGIN
    locked := start_protocol_operation(p_session,p_actor,'remove');
    IF locked.state<>'draft' THEN RAISE EXCEPTION 'Protocol is published' USING ERRCODE='55000'; END IF;
    DELETE FROM participations WHERE id=p_participation AND session_id=p_session;
    IF NOT FOUND THEN RAISE NO_DATA_FOUND; END IF;
    PERFORM finish_protocol_operation();
END $$;

CREATE FUNCTION validate_classification(p_protocol sessions) RETURNS void LANGUAGE plpgsql AS $$
DECLARE
    invalid boolean;
BEGIN
    SELECT count(p.id)=0 OR count(coalesce(d.position,q.position))<>count(DISTINCT coalesce(d.position,q.position))
           OR count(*) FILTER (WHERE d.fastest_lap)>1
    INTO invalid FROM participations p
    LEFT JOIN race_results d ON d.participation_id=p.id LEFT JOIN qualifying_results q ON q.participation_id=p.id
    WHERE p.session_id=p_protocol.id;
    IF invalid THEN
        RAISE EXCEPTION 'Classification must contain entries, distinct known positions and at most one fastest lap'
        USING ERRCODE='23514';
    END IF;
END $$;
CREATE FUNCTION validate_session(p_protocol sessions, p_require_fastest boolean DEFAULT true)
RETURNS void LANGUAGE plpgsql AS $$
DECLARE
    invalid boolean;
    historical rule_sets;
BEGIN
    IF NOT EXISTS (SELECT FROM participations WHERE session_id=p_protocol.id) THEN
        RAISE EXCEPTION 'The protocol is empty' USING ERRCODE='23514';
    END IF;
    IF p_protocol.kind='qualifying' THEN
        SELECT count(*)<>count(q.position)
        INTO invalid FROM participations p LEFT JOIN qualifying_results q ON q.participation_id=p.id
        WHERE p.session_id=p_protocol.id;
    ELSE
        SELECT v.* INTO STRICT historical FROM rule_sets v JOIN seasons y ON y.rule_id=v.id
        JOIN rounds r ON r.season_id=y.id WHERE r.id=p_protocol.round_id FOR SHARE OF y;
        IF NOT historical.supported OR p_protocol.full_points IS DISTINCT FROM true OR NOT EXISTS (
            SELECT FROM rule_scales WHERE rule_id=historical.id AND kind=p_protocol.kind
        ) THEN
            RAISE EXCEPTION 'A managed session requires a supported scoring scale and distance' USING ERRCODE='23514';
        END IF;
        SELECT count(*)<>count(d.status)
           OR count(*) FILTER (WHERE d.status IN ('finished','classified') AND d.position IS NULL)>0
           OR (p_require_fastest AND p_protocol.kind='race' AND historical.fastest_top IS NOT NULL
               AND count(*) FILTER (WHERE d.fastest_lap)=0
               AND count(*) FILTER (WHERE d.position<=historical.fastest_top AND d.fastest_lap IS NULL)>0)
        INTO invalid FROM participations p LEFT JOIN race_results d ON d.participation_id=p.id
        WHERE p.session_id=p_protocol.id;
    END IF;
    IF invalid THEN
        RAISE EXCEPTION 'Incomplete or conflicting classification' USING ERRCODE='23514';
    END IF;
END $$;

-- Keep a separate amount per rule version. No rounded intermediate totals.
CREATE FUNCTION recalculate_session(p_session integer) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO result_points (participation_id,rule_id,points)
    SELECT p.id,v.id, CASE
        WHEN s.kind='qualifying' THEN NULL
        WHEN NOT v.supported OR s.full_points IS DISTINCT FROM true OR NOT scales.available THEN NULL
        WHEN d.status IN ('dsq','dnf','dns') THEN 0
        WHEN d.status IS NULL OR d.position IS NULL THEN NULL
        WHEN s.kind='race' AND d.position<=v.fastest_top AND d.fastest_lap IS NULL AND NOT lap.known THEN NULL
        ELSE coalesce(scale.points,0) + CASE WHEN s.kind='race' AND d.fastest_lap AND d.position<=v.fastest_top
                                            THEN v.fastest_bonus ELSE 0 END END
    FROM sessions s JOIN rounds r ON r.id=s.round_id JOIN seasons y ON y.id=r.season_id
    JOIN participations p ON p.session_id=s.id LEFT JOIN race_results d ON d.participation_id=p.id
    JOIN rule_sets v ON v.id=y.rule_id OR v.active OR EXISTS (
        SELECT FROM result_points previous WHERE previous.participation_id=p.id AND previous.rule_id=v.id
    )
    LEFT JOIN rule_scales scale ON scale.rule_id=v.id AND scale.kind=s.kind AND scale.position=d.position
    CROSS JOIN LATERAL (SELECT EXISTS (
        SELECT FROM rule_scales rc WHERE rc.rule_id=v.id AND rc.kind=s.kind
    ) AS available) scales
    CROSS JOIN LATERAL (SELECT EXISTS (
        SELECT FROM participations other JOIN race_results detail ON detail.participation_id=other.id
        WHERE other.session_id=s.id AND detail.fastest_lap
    ) AS known) lap
    WHERE s.id=p_session
    ON CONFLICT (participation_id,rule_id) DO UPDATE SET points=excluded.points;
END $$;

CREATE FUNCTION set_session_full_points(p_session integer,p_full_points boolean,p_actor text)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE
    locked sessions;
BEGIN
    locked := start_protocol_operation(p_session,p_actor,'scoring_distance');
    IF locked.managed AND p_full_points IS DISTINCT FROM true THEN
        RAISE EXCEPTION 'A managed session requires the full scoring scale' USING ERRCODE='23514';
    END IF;
    IF locked.full_points IS DISTINCT FROM p_full_points THEN
        UPDATE sessions SET full_points=p_full_points WHERE id=p_session;
        IF locked.state='published' THEN PERFORM recalculate_session(p_session); END IF;
    END IF;
    PERFORM finish_protocol_operation();
END $$;

-- Changing the comparison version is an infrequent maintenance operation.
-- The table lock also prevents a concurrent publication using the old version.
CREATE FUNCTION activate_rule_set(p_rule integer) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    LOCK TABLE sessions IN EXCLUSIVE MODE;
    IF NOT EXISTS (SELECT FROM rule_sets WHERE id=p_rule AND supported) THEN
        RAISE EXCEPTION 'Unknown or unsupported comparison rule' USING ERRCODE='22023';
    END IF;
    UPDATE rule_sets SET active=false WHERE active AND id<>p_rule;
    UPDATE rule_sets SET active=true WHERE id=p_rule AND NOT active;
    PERFORM recalculate_session(id) FROM sessions WHERE state='published';
END $$;

CREATE FUNCTION publish_protocol(p_session integer,p_actor text,p_managed boolean)
RETURNS void LANGUAGE plpgsql AS $$
DECLARE
    locked sessions;
BEGIN
    locked := start_protocol_operation(p_session,p_actor,CASE WHEN p_managed THEN 'publish' ELSE 'publish_archive' END);
    IF locked.state<>'draft' THEN RAISE EXCEPTION 'Protocol is already published' USING ERRCODE='55000'; END IF;
    PERFORM FROM seasons y JOIN rounds r ON r.season_id=y.id WHERE r.id=locked.round_id FOR SHARE OF y;
    PERFORM validate_classification(locked);
    IF p_managed THEN PERFORM validate_session(locked); END IF;
    PERFORM recalculate_session(p_session);
    UPDATE sessions SET state='published', managed=p_managed WHERE id=p_session;
    PERFORM finish_protocol_operation();
END $$;
CREATE FUNCTION publish_session(p_session integer,p_actor text) RETURNS void LANGUAGE sql
SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$ SELECT publish_protocol(p_session,p_actor,true) $$;
CREATE FUNCTION publish_archive(p_session integer,p_actor text) RETURNS void LANGUAGE sql
SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$ SELECT publish_protocol(p_session,p_actor,false) $$;

CREATE FUNCTION import_result(p_session integer,p_driver integer,p_entry integer,p_values jsonb,p_actor text)
RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE
    locked sessions;
    participation_key integer;
BEGIN
    locked := start_protocol_operation(p_session,p_actor,'import');
    participation_key := write_participation(locked,p_driver,p_entry,p_values);
    IF locked.state='published' THEN
        PERFORM validate_classification(locked);
        IF locked.managed THEN PERFORM validate_session(locked); END IF;
        PERFORM recalculate_session(p_session);
    END IF;
    PERFORM finish_protocol_operation();
    RETURN participation_key;
END $$;

CREATE FUNCTION import_protocol_results(p_session integer,p_rows jsonb,p_actor text)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
DECLARE
    locked sessions;
    entry_row record;
BEGIN
    locked := start_protocol_operation(p_session,p_actor,'import');
    FOR entry_row IN SELECT * FROM jsonb_to_recordset(p_rows) AS row(driver integer,entry integer,patch jsonb)
    LOOP
        PERFORM write_participation(locked,entry_row.driver,entry_row.entry,entry_row.patch);
    END LOOP;
    IF locked.state='published' THEN
        PERFORM validate_classification(locked);
        IF locked.managed THEN PERFORM validate_session(locked); END IF;
        PERFORM recalculate_session(p_session);
    END IF;
    PERFORM finish_protocol_operation();
END $$;
CREATE FUNCTION position_after_move(pos integer,old_pos integer,new_pos integer)
RETURNS integer LANGUAGE sql IMMUTABLE AS $$
    SELECT CASE
        WHEN pos>=new_pos AND (old_pos IS NULL OR pos<old_pos) THEN pos+1
        WHEN pos>old_pos AND (new_pos IS NULL OR pos<=new_pos) THEN pos-1
        ELSE pos END
$$;
CREATE FUNCTION revise_result(p_session integer,p_participation integer,p_values jsonb,p_actor text,p_dsq boolean)
RETURNS void LANGUAGE plpgsql AS $$
DECLARE
    locked sessions;
    old_position integer;
    new_position integer;
    old_status text;
    old_fastest boolean;
BEGIN
    locked := start_protocol_operation(p_session,p_actor,CASE WHEN p_dsq THEN 'disqualify' ELSE 'correct' END);
    IF locked.state<>'published' THEN RAISE EXCEPTION 'Protocol is a draft' USING ERRCODE='55000'; END IF;
    SELECT coalesce(q.position,d.position),d.status,d.fastest_lap INTO STRICT old_position,old_status,old_fastest
    FROM participations p LEFT JOIN qualifying_results q ON q.participation_id=p.id
    LEFT JOIN race_results d ON d.participation_id=p.id WHERE p.id=p_participation AND p.session_id=p_session;
    IF p_dsq THEN
        IF locked.kind='qualifying' OR old_status='dsq' THEN
            RAISE EXCEPTION 'Disqualification requires a race or sprint and a non-disqualified entry' USING ERRCODE='55000';
        END IF;
        p_values := '{"position":null,"status":"dsq","fastest_lap":false}'::jsonb;
        IF old_fastest THEN
            -- Lap times of the remaining field are unavailable. A replacement
            -- fastest lap must be confirmed before the historical bonus is known.
            UPDATE race_results d SET fastest_lap=NULL FROM participations p
            WHERE p.id=d.participation_id AND p.session_id=p_session AND p.id<>p_participation
                AND (d.status IS NULL OR d.status NOT IN ('dsq','dns')) AND d.fastest_lap IS NOT NULL;
        END IF;
    ELSIF p_values->>'status'='dsq' AND old_status IS DISTINCT FROM 'dsq' THEN
        RAISE EXCEPTION 'Use disqualify_result to exclude a driver' USING ERRCODE='55000';
    ELSIF locked.kind<>'qualifying' AND (p_values->>'fastest_lap')::boolean THEN
        UPDATE race_results d SET fastest_lap=false FROM participations p
        WHERE p.id=d.participation_id AND p.session_id=p_session AND p.id<>p_participation AND d.fastest_lap;
    END IF;
    IF p_values ? 'position' THEN
        new_position := (p_values->>'position')::integer;
        IF new_position IS DISTINCT FROM old_position THEN
            -- Close the old slot and open the new one, including demotion/promotion.
            IF locked.kind='qualifying' THEN
                UPDATE qualifying_results q SET position=position_after_move(q.position,old_position,new_position)
                FROM participations p WHERE q.participation_id=p.id AND p.session_id=p_session
                    AND p.id<>p_participation AND q.position IS NOT NULL
                    AND q.position<>position_after_move(q.position,old_position,new_position);
            ELSE
                UPDATE race_results d SET position=position_after_move(d.position,old_position,new_position)
                FROM participations p WHERE d.participation_id=p.id AND p.session_id=p_session
                    AND p.id<>p_participation AND d.position IS NOT NULL
                    AND d.position<>position_after_move(d.position,old_position,new_position);
            END IF;
        END IF;
    END IF;
    PERFORM write_detail(locked.kind,p_participation,p_values);
    PERFORM validate_classification(locked);
    IF locked.managed THEN PERFORM validate_session(locked,NOT (p_dsq AND coalesce(old_fastest,false))); END IF;
    PERFORM recalculate_session(p_session);
    PERFORM finish_protocol_operation();
END $$;
CREATE FUNCTION correct_result(p_session integer,p_participation integer,p_values jsonb,p_actor text)
RETURNS void LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
    SELECT revise_result(p_session,p_participation,p_values,p_actor,false)
$$;
CREATE FUNCTION disqualify_result(p_session integer,p_participation integer,p_actor text)
RETURNS void LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
    SELECT revise_result(p_session,p_participation,NULL,p_actor,true)
$$;
