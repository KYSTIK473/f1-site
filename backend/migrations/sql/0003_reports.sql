CREATE VIEW v_session_results AS
SELECT p.id AS participation_id,s.id AS session_id,s.kind,s.state,r.id AS round_id,
    r.season_id,p.driver_id,p.entry_id,e.constructor_id,d.grid,
    coalesce(q.position,d.position) AS position,d.status,d.fastest_lap,q.q1_ms,q.q2_ms,q.q3_ms,
    h.points AS historical_points,m.points AS modern_points,current_rules.year AS modern_year,
    r.number AS round_number,r.name AS round_name,r.circuit_id,y.year
FROM participations p JOIN sessions s ON s.id=p.session_id
JOIN entries e ON e.id=p.entry_id JOIN rounds r ON r.id=s.round_id JOIN seasons y ON y.id=r.season_id
LEFT JOIN qualifying_results q ON q.participation_id=p.id
LEFT JOIN race_results d ON d.participation_id=p.id
LEFT JOIN rule_sets current_rules ON current_rules.active
LEFT JOIN result_points h ON h.participation_id=p.id AND h.rule_id=y.rule_id
LEFT JOIN result_points m ON m.participation_id=p.id AND m.rule_id=current_rules.id;
CREATE VIEW v_protocol AS SELECT * FROM v_session_results WHERE state='published';
CREATE VIEW v_driver_history AS
SELECT v.*,d.name AS driver_name,t.name AS constructor_name,c.name AS circuit_name
FROM v_protocol v JOIN drivers d ON d.id=v.driver_id JOIN constructors t ON t.id=v.constructor_id
JOIN circuits c ON c.id=v.circuit_id;
CREATE MATERIALIZED VIEW driver_career AS
SELECT d.id AS driver_id,
    count(v.participation_id) FILTER (WHERE v.status IN ('finished','classified','dnf')) AS starts,
    count(v.participation_id) FILTER (WHERE v.position=1) AS wins,
    count(v.participation_id) FILTER (WHERE v.position BETWEEN 1 AND 3) AS podiums
FROM drivers d LEFT JOIN v_protocol v ON v.driver_id=d.id AND v.kind='race'
GROUP BY d.id;
CREATE UNIQUE INDEX driver_career_driver ON driver_career(driver_id);
CREATE TABLE report_refresh (name text PRIMARY KEY, refreshed_at timestamptz NOT NULL);
INSERT INTO report_refresh VALUES ('driver_career',clock_timestamp());
CREATE FUNCTION refresh_driver_career() RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public,pg_temp AS $$
BEGIN
    REFRESH MATERIALIZED VIEW driver_career;
    UPDATE report_refresh SET refreshed_at=clock_timestamp() WHERE name='driver_career';
END $$;
