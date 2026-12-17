-- The deployment bootstrap owns login/password management. A plain database
-- without the optional group roles still supports migration and local tests.
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
DO $$
DECLARE
    fn regprocedure;
    role_name text;
BEGIN
    FOR fn IN
        SELECT oid::regprocedure FROM pg_proc
        WHERE pronamespace='public'::regnamespace AND proname=ANY(ARRAY[
            'start_protocol_operation','finish_protocol_operation','write_detail','write_participation',
            'validate_session','validate_classification','recalculate_session','publish_protocol','revise_result',
            'set_session_full_points','activate_rule_set',
            'audit_championship_change','put_result','remove_result','correct_result','disqualify_result',
            'import_result','import_protocol_results','publish_archive','publish_session','refresh_driver_career'
        ])
    LOOP EXECUTE format('REVOKE ALL ON FUNCTION %s FROM PUBLIC',fn); END LOOP;
    FOREACH role_name IN ARRAY ARRAY['f1_app','f1_import'] LOOP
        IF EXISTS (SELECT FROM pg_roles WHERE rolname=role_name) THEN
            EXECUTE format('GRANT USAGE ON SCHEMA public TO %I',role_name);
            EXECUTE format('GRANT SELECT,INSERT,UPDATE,DELETE ON seasons,circuits,drivers,constructors,
               rounds,entries,sessions TO %I',role_name);
            EXECUTE format('GRANT SELECT ON participations,result_statuses,race_results,qualifying_results,
               rule_sets,rule_scales,result_points,v_session_results,v_protocol,v_driver_history,
               driver_career,report_refresh,audit_log TO %I',role_name);
            EXECUTE format('GRANT USAGE ON SEQUENCE seasons_id_seq,circuits_id_seq,drivers_id_seq,
               constructors_id_seq,rounds_id_seq,entries_id_seq,sessions_id_seq TO %I',role_name);
            EXECUTE format('GRANT EXECUTE ON FUNCTION refresh_driver_career(),
                set_session_full_points(integer,boolean,text) TO %I',role_name);
        END IF;
    END LOOP;
    IF EXISTS (SELECT FROM pg_roles WHERE rolname='f1_app') THEN
        GRANT EXECUTE ON FUNCTION put_result(integer,integer,integer,jsonb,text),
            remove_result(integer,integer,text),publish_session(integer,text),
            correct_result(integer,integer,jsonb,text),disqualify_result(integer,integer,text) TO f1_app;
    END IF;
    IF EXISTS (SELECT FROM pg_roles WHERE rolname='f1_import') THEN
        GRANT EXECUTE ON FUNCTION import_result(integer,integer,integer,jsonb,text),
            import_protocol_results(integer,jsonb,text),publish_archive(integer,text),
            correct_result(integer,integer,jsonb,text),disqualify_result(integer,integer,text) TO f1_import;
    END IF;
END $$;
