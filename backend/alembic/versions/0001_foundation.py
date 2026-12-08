"""Initial knowledge store and external-content full-text index."""

from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None


def upgrade():
    op.create_table(
        "items",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("source_key", sa.String, nullable=False, unique=True),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("category", sa.String, nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("structured", sa.JSON, nullable=False),
        sa.Column("verification", sa.String, nullable=False),
        sa.Column("updated_at", sa.String, nullable=False),
    )
    op.create_index("ix_items_name", "items", ["name"])
    op.create_index("ix_items_category", "items", ["category"])
    op.create_table(
        "raw_records",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("source", sa.String, nullable=False),
        sa.Column("source_key", sa.String, nullable=False),
        sa.Column("revision", sa.String, nullable=False),
        sa.Column("url", sa.String, nullable=False),
        sa.Column("retrieved_at", sa.String, nullable=False),
        sa.Column("payload", sa.JSON, nullable=False),
        sa.Column("license", sa.String, nullable=False),
        sa.UniqueConstraint("source", "source_key", "revision"),
    )
    op.create_index("ix_raw_records_source_key", "raw_records", ["source_key"])
    op.create_index("ix_raw_records_source", "raw_records", ["source"])
    op.create_table(
        "sources",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("status", sa.String, nullable=False),
        sa.Column("message", sa.String, nullable=False),
        sa.Column("last_attempt", sa.String),
        sa.Column("last_success", sa.String),
        sa.Column("details", sa.JSON, nullable=False),
    )
    op.create_table(
        "sync_runs",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("started_at", sa.String, nullable=False),
        sa.Column("finished_at", sa.String),
        sa.Column("status", sa.String, nullable=False),
        *[
            sa.Column(n, sa.Integer, nullable=False)
            for n in ["progress", "changed", "failed", "conflicts"]
        ],
    )
    op.create_table(
        "settings",
        sa.Column("key", sa.String, primary_key=True),
        sa.Column("value", sa.JSON, nullable=False),
    )
    op.create_table(
        "rules",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("specification", sa.JSON, nullable=False),
        sa.Column("verification", sa.String, nullable=False),
    )
    op.execute(
        "CREATE VIRTUAL TABLE items_fts USING fts5(name, description, content='items', content_rowid='rowid', tokenize='unicode61 remove_diacritics 2')"
    )
    op.execute(
        "CREATE TRIGGER items_ai AFTER INSERT ON items BEGIN INSERT INTO items_fts(rowid,name,description) VALUES(new.rowid,new.name,new.description); END"
    )
    op.execute(
        "CREATE TRIGGER items_ad AFTER DELETE ON items BEGIN INSERT INTO items_fts(items_fts,rowid,name,description) VALUES('delete',old.rowid,old.name,old.description); END"
    )
    op.execute(
        "CREATE TRIGGER items_au AFTER UPDATE ON items BEGIN INSERT INTO items_fts(items_fts,rowid,name,description) VALUES('delete',old.rowid,old.name,old.description); INSERT INTO items_fts(rowid,name,description) VALUES(new.rowid,new.name,new.description); END"
    )


def downgrade():
    for name in ["items_ai", "items_ad", "items_au"]:
        op.execute(f"DROP TRIGGER {name}")
    op.execute("DROP TABLE items_fts")
    for name in ["rules", "settings", "sync_runs", "sources", "raw_records", "items"]:
        op.drop_table(name)
