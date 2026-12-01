from alembic import op
import sqlalchemy as sa


revision = "20261201_0003"
down_revision = "20261007_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "bookings" in inspector.get_table_names():
        columns = {column["name"] for column in inspector.get_columns("bookings")}
        if "lunch" not in columns:
            op.add_column(
                "bookings",
                sa.Column("lunch", sa.Boolean(), nullable=False, server_default=sa.false()),
            )
        if "snacks" not in columns:
            op.add_column(
                "bookings",
                sa.Column("snacks", sa.Boolean(), nullable=False, server_default=sa.false()),
            )
    if bind.dialect.name == "postgresql":
        op.execute(
            "ALTER TYPE flexdesk_login_event ADD VALUE IF NOT EXISTS 'password_change'"
        )


def downgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "bookings" in inspector.get_table_names():
        columns = {column["name"] for column in inspector.get_columns("bookings")}
        if "snacks" in columns:
            op.drop_column("bookings", "snacks")
        if "lunch" in columns:
            op.drop_column("bookings", "lunch")
