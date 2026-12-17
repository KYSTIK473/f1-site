\getenv migrator_password MIGRATOR_PASSWORD
\getenv app_password APP_PASSWORD
\getenv import_password IMPORT_PASSWORD
CREATE ROLE f1_app NOLOGIN;
CREATE ROLE f1_import NOLOGIN;
CREATE ROLE f1_migrator LOGIN PASSWORD :'migrator_password';
CREATE ROLE f1_web LOGIN PASSWORD :'app_password' IN ROLE f1_app;
CREATE ROLE f1_loader LOGIN PASSWORD :'import_password' IN ROLE f1_import;
ALTER DATABASE f1 OWNER TO f1_migrator;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO f1_migrator;
