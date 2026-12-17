from alembic import context

from app.database import Base, engine


def include_name(name, type_, parent_names):
    # PostGIS owns this table and manages its lifecycle.
    return type_ != "table" or name != "spatial_ref_sys"


def run_migrations(**options):
    context.configure(
        target_metadata=Base.metadata, include_name=include_name, **options
    )
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations(url=engine.url, literal_binds=True)
else:
    with engine.connect() as connection:
        # Keep extension schemas such as tiger outside autogeneration.
        connection.exec_driver_sql("SET search_path TO public")
        connection.commit()
        run_migrations(connection=connection)

