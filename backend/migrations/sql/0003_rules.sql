INSERT INTO rule_sets (name,year,supported,active,fastest_bonus,fastest_top) VALUES
    ('Исторические исключения вне покрытия',1950,false,false,0,NULL),
    ('Полная дистанция · 2003–2009',2003,true,false,0,NULL),
    ('Полная дистанция · 2010–2018',2010,true,false,0,NULL),
    ('Быстрый круг · 2019–2020',2019,true,false,1,10),
    ('Спринт до трёх очков · 2021',2021,true,false,1,10),
    ('Спринт до восьми очков и быстрый круг · 2022–2024',2022,true,false,1,10),
    ('Полная дистанция · 2025',2025,true,false,0,NULL),
    ('Полная дистанция · 2026',2026,true,true,0,NULL);
INSERT INTO rule_scales (rule_id,kind,position,points)
SELECT r.id, 'race', x.pos, x.points
FROM rule_sets r CROSS JOIN LATERAL unnest(
    CASE r.year WHEN 2003 THEN ARRAY[10,8,6,5,4,3,2,1]
         ELSE ARRAY[25,18,15,12,10,8,6,4,2,1] END
) WITH ORDINALITY AS x(points,pos)
WHERE r.supported;
INSERT INTO rule_scales (rule_id,kind,position,points)
SELECT r.id,'sprint',x.pos,x.points FROM rule_sets r CROSS JOIN LATERAL unnest(
    CASE r.year WHEN 2021 THEN ARRAY[3,2,1] ELSE ARRAY[8,7,6,5,4,3,2,1] END
) WITH ORDINALITY AS x(points,pos)
WHERE r.year>=2021;

CREATE FUNCTION rule_for_year(season_year integer) RETURNS integer
LANGUAGE sql STABLE AS $$
    SELECT id FROM rule_sets WHERE year = CASE
        WHEN season_year=2099 OR season_year BETWEEN 2022 AND 2024 THEN 2022
        WHEN season_year BETWEEN 2003 AND 2009 THEN 2003
        WHEN season_year BETWEEN 2010 AND 2018 THEN 2010
        WHEN season_year BETWEEN 2019 AND 2020 THEN 2019
        WHEN season_year IN (2021,2025,2026) THEN season_year ELSE 1950 END
$$;
UPDATE seasons SET rule_id=rule_for_year(year) WHERE rule_id IS NULL;
ALTER TABLE seasons ALTER COLUMN rule_id SET NOT NULL;
CREATE FUNCTION default_season_rule() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    NEW.rule_id := coalesce(NEW.rule_id, rule_for_year(NEW.year));
    RETURN NEW;
END $$;
CREATE TRIGGER default_season_rule BEFORE INSERT ON seasons
FOR EACH ROW EXECUTE FUNCTION default_season_rule();

ALTER TABLE sessions ADD COLUMN managed boolean NOT NULL DEFAULT false;
CREATE TABLE result_points (
    participation_id integer NOT NULL REFERENCES participations ON DELETE CASCADE,
    rule_id integer NOT NULL REFERENCES rule_sets,
    points numeric(6,2) CHECK (points >= 0),
    PRIMARY KEY (participation_id,rule_id)
);
CREATE TABLE audit_log (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    entity text NOT NULL,
    entity_id integer NOT NULL,
    operation text NOT NULL,
    actor text NOT NULL,
    before_data jsonb,
    after_data jsonb,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
