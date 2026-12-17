-- Confirmed participation and scoring eligibility are distinct facts. A DSQ
-- can precede the start, while NC from a completed lap confirms the start.
ALTER TABLE result_statuses
    ADD COLUMN confirms_start boolean NOT NULL DEFAULT false,
    ADD COLUMN scores_zero boolean NOT NULL DEFAULT false;
INSERT INTO result_statuses (code,label,confirms_start,scores_zero)
VALUES ('unclassified','Не классифицирован',true,true)
ON CONFLICT (code) DO UPDATE SET label=excluded.label,
    confirms_start=excluded.confirms_start, scores_zero=excluded.scores_zero;
UPDATE result_statuses SET confirms_start=true WHERE code IN ('finished','classified','dnf');
UPDATE result_statuses SET scores_zero=true WHERE code IN ('dnf','dns','dsq');

CREATE OR REPLACE FUNCTION recalculate_session(p_session integer) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    WITH protocol AS (
        SELECT s.id,s.kind,s.full_points,y.rule_id AS historical_rule,
               EXISTS (SELECT FROM participations p JOIN race_results d ON d.participation_id=p.id
                       WHERE p.session_id=s.id AND d.fastest_lap) AS fastest_known
        FROM sessions s JOIN rounds r ON r.id=s.round_id JOIN seasons y ON y.id=r.season_id
        WHERE s.id=p_session
    )
    INSERT INTO result_points (participation_id,rule_id,points)
    SELECT p.id,v.id, CASE
        WHEN s.kind='qualifying' OR NOT v.supported OR s.full_points IS DISTINCT FROM true THEN NULL
        WHEN NOT EXISTS (SELECT FROM rule_scales WHERE rule_id=v.id AND kind=s.kind) THEN NULL
        WHEN status.scores_zero THEN 0
        WHEN d.status IS NULL OR d.position IS NULL THEN NULL
        WHEN s.kind='race' AND d.position<=v.fastest_top AND d.fastest_lap IS NULL AND NOT s.fastest_known THEN NULL
        ELSE coalesce(scale.points,0) + CASE WHEN s.kind='race' AND d.fastest_lap AND d.position<=v.fastest_top
                                            THEN v.fastest_bonus ELSE 0 END END
    FROM protocol s JOIN participations p ON p.session_id=s.id
    LEFT JOIN race_results d ON d.participation_id=p.id LEFT JOIN result_statuses status ON status.code=d.status
    JOIN rule_sets v ON v.id=s.historical_rule OR v.active OR EXISTS (
        SELECT FROM result_points previous WHERE previous.participation_id=p.id AND previous.rule_id=v.id
    )
    LEFT JOIN rule_scales scale ON scale.rule_id=v.id AND scale.kind=s.kind AND scale.position=d.position
    ON CONFLICT (participation_id,rule_id) DO UPDATE SET points=excluded.points;
END $$;

-- Missing original facts remain NULL until a provider row supplies evidence.
SELECT recalculate_session(s.id) FROM sessions s WHERE s.state='published' AND EXISTS (
    SELECT FROM participations p JOIN race_results d ON d.participation_id=p.id
    WHERE p.session_id=s.id AND d.status='unclassified'
);

DROP MATERIALIZED VIEW driver_career;
CREATE MATERIALIZED VIEW driver_career AS
SELECT d.id AS driver_id,
    count(v.participation_id) FILTER (WHERE status.confirms_start) AS starts,
    count(v.participation_id) FILTER (WHERE v.position=1) AS wins,
    count(v.participation_id) FILTER (WHERE v.position BETWEEN 1 AND 3) AS podiums
FROM drivers d LEFT JOIN v_protocol v ON v.driver_id=d.id AND v.kind='race'
LEFT JOIN result_statuses status ON status.code=v.status
GROUP BY d.id WITH NO DATA;
CREATE UNIQUE INDEX driver_career_driver ON driver_career(driver_id);
DO $$
BEGIN
    IF EXISTS (SELECT FROM pg_roles WHERE rolname='f1_app') THEN GRANT SELECT ON driver_career TO f1_app; END IF;
    IF EXISTS (SELECT FROM pg_roles WHERE rolname='f1_import') THEN GRANT SELECT ON driver_career TO f1_import; END IF;
END $$;
SELECT refresh_driver_career();
