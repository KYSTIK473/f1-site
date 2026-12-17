"""Server sessions and snapshot questions for Grill the Grid."""

from alembic import op

revision = "0005_access"
down_revision = "0004_imports"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE admin_users (
            id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            username text UNIQUE NOT NULL CHECK (length(trim(username)) BETWEEN 1 AND 100),
            password_hash text NOT NULL,
            role text NOT NULL DEFAULT 'admin' CHECK (role='admin')
        );
        CREATE TABLE admin_sessions (
            token_hash text PRIMARY KEY,
            user_id integer NOT NULL REFERENCES admin_users ON DELETE CASCADE,
            csrf_token text NOT NULL,
            expires_at timestamptz NOT NULL
        );
        CREATE INDEX admin_sessions_expiry ON admin_sessions(expires_at);
        CREATE TABLE quiz_questions (
            id uuid PRIMARY KEY,
            created_at timestamptz NOT NULL DEFAULT now(),
            question text NOT NULL, options jsonb NOT NULL,
            correct_driver_id integer NOT NULL,
            explanation text NOT NULL, answer integer
        );
        DO $$ BEGIN
            IF EXISTS (SELECT FROM pg_roles WHERE rolname='f1_app') THEN
                GRANT SELECT ON admin_users TO f1_app;
                GRANT SELECT, INSERT, DELETE ON admin_sessions TO f1_app;
                GRANT SELECT, INSERT, UPDATE, DELETE ON quiz_questions TO f1_app;
            END IF;
        END $$;
    """)


def downgrade():
    op.execute("DROP TABLE quiz_questions, admin_sessions, admin_users")
