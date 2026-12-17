-- Dedicated empty benchmark database at revision 0005_access.
-- The runner supplies :nrounds. Twenty real participations are inserted per session.
INSERT INTO drivers (name,nationality)
SELECT 'Benchmark driver ' || g, 'Test' FROM generate_series(1,1000) g;
INSERT INTO constructors (name)
SELECT 'Benchmark team ' || g FROM generate_series(1,100) g;
INSERT INTO circuits (name,country)
SELECT 'Benchmark circuit ' || g, 'Test' FROM generate_series(1,250) g;
INSERT INTO seasons (year,name)
SELECT 2200+g,'Benchmark season ' || g FROM generate_series(0,(:nrounds-1)/50) g;
INSERT INTO rounds (season_id,circuit_id,number,name)
SELECT 1+(g-1)/50, 1+(g-1)%250, 1+(g-1)%50, 'Benchmark round ' || g
FROM generate_series(1,:nrounds) g ORDER BY g;
INSERT INTO entries(season_id,constructor_id)
SELECT s.id,1+((s.id-1)*7+slot)%100 FROM seasons s CROSS JOIN generate_series(0,9) slot;
INSERT INTO sessions(round_id,kind)
SELECT id,'race' FROM rounds ORDER BY id;
SELECT put_result(s.id, 1+((s.id-1)*7+slot-1)%1000, e.id,
                  jsonb_build_object('grid',slot,'position',slot,'status','finished','fastest_lap',slot=1),
                  'synthetic fixture')
FROM sessions s JOIN rounds r ON r.id=s.round_id CROSS JOIN generate_series(1,20) slot
JOIN entries e ON true
WHERE e.season_id=r.season_id AND e.constructor_id=1+((r.season_id-1)*7+(slot-1)/2)%100;
SELECT publish_archive(id,'synthetic fixture') FROM sessions;
