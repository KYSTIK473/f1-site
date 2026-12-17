"""Expose gaps in the source archive alongside each affected round."""

from alembic import op

revision = "0007_archive_coverage"
down_revision = "0006_performance"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE archive_omissions (
            round_id integer NOT NULL REFERENCES rounds ON DELETE CASCADE,
            kind text NOT NULL CHECK (kind IN ('race','sprint','qualifying')),
            source text NOT NULL, reason text NOT NULL CHECK (length(trim(reason)) > 0),
            batch_id integer NOT NULL REFERENCES import_batches,
            PRIMARY KEY (round_id,kind,source)
        );
        DO $$ BEGIN
            IF EXISTS(SELECT FROM pg_roles WHERE rolname='f1_app') THEN
                GRANT SELECT ON archive_omissions TO f1_app;
            END IF;
            IF EXISTS(SELECT FROM pg_roles WHERE rolname='f1_import') THEN
                GRANT SELECT,INSERT,UPDATE,DELETE ON archive_omissions TO f1_import;
            END IF;
        END $$;
    """)


def downgrade():
    op.execute("DROP TABLE archive_omissions")
