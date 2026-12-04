"""Casus-structuur: aparte tabellen studenten en begeleiders, interesses en SQL-views

- studenten en begeleiders krijgen een eigen tabel (id, voornaam, achternaam)
- users wordt alleen nog een inlogaccount (rol student of admin) met een koppeling naar studenten
- stages verwijst naar studenten/begeleiders i.p.v. users
- nieuwe tabel interesses (bezoekers tonen interesse voor een stage)
- views v_stage_overzicht, v_instelling_statistiek en v_begeleider_statistiek

Bestaande gegevens worden overgezet (ids blijven gelijk). De rol 'docent' wordt
'admin'; begeleiders loggen volgens de casus niet in, hun account vervalt.

Revision ID: 2b7c9d1e4f60
Revises: 95bf7e84f556
Create Date: 2026-12-04 11:00:00
"""
from alembic import op
import sqlalchemy as sa


revision = '2b7c9d1e4f60'
down_revision = '95bf7e84f556'
branch_labels = None
depends_on = None


VIEWS = {
    'v_stage_overzicht': """
        CREATE VIEW v_stage_overzicht AS
        SELECT s.id                                   AS stage_id,
               s.periode                              AS periode,
               s.cijfer                               AS cijfer,
               i.id                                   AS instelling_id,
               i.naam                                 AS instelling_naam,
               i.soort                                AS instelling_soort,
               st.id                                  AS student_id,
               st.voornaam || ' ' || st.achternaam    AS student_naam,
               b.id                                   AS begeleider_id,
               b.voornaam || ' ' || b.achternaam      AS begeleider_naam,
               CASE WHEN s.student_id IS NULL THEN 1 ELSE 0 END AS beschikbaar,
               (SELECT COUNT(*) FROM interesses x WHERE x.stage_id = s.id) AS aantal_interesses
        FROM stages s
        JOIN instellingen i      ON i.id = s.instelling_id
        LEFT JOIN studenten st   ON st.id = s.student_id
        LEFT JOIN begeleiders b  ON b.id = s.begeleider_id
    """,
    'v_instelling_statistiek': """
        CREATE VIEW v_instelling_statistiek AS
        SELECT i.id                                              AS instelling_id,
               i.naam                                            AS naam,
               i.soort                                           AS soort,
               COUNT(s.id)                                       AS aantal_stages,
               COUNT(s.id) - COUNT(s.student_id)                 AS aantal_open,
               ROUND(AVG(s.cijfer), 1)                           AS gemiddeld_cijfer
        FROM instellingen i
        LEFT JOIN stages s ON s.instelling_id = i.id
        GROUP BY i.id, i.naam, i.soort
    """,
    'v_begeleider_statistiek': """
        CREATE VIEW v_begeleider_statistiek AS
        SELECT b.id                                AS begeleider_id,
               b.voornaam || ' ' || b.achternaam   AS naam,
               COUNT(s.id)                         AS aantal_stages,
               ROUND(AVG(s.cijfer), 1)             AS gemiddeld_cijfer
        FROM begeleiders b
        LEFT JOIN stages s ON s.begeleider_id = b.id
        GROUP BY b.id, b.voornaam, b.achternaam
    """,
}


def upgrade():
    # 1. Casus-tabellen studenten en begeleiders, gevuld vanuit users
    op.create_table(
        'studenten',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('voornaam', sa.String(80), nullable=False),
        sa.Column('achternaam', sa.String(80), nullable=False),
    )
    op.create_table(
        'begeleiders',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('voornaam', sa.String(80), nullable=False),
        sa.Column('achternaam', sa.String(80), nullable=False),
    )
    op.execute("INSERT INTO studenten (id, voornaam, achternaam) "
               "SELECT id, voornaam, achternaam FROM users WHERE role = 'student'")
    op.execute("INSERT INTO begeleiders (id, voornaam, achternaam) "
               "SELECT id, voornaam, achternaam FROM users WHERE role = 'begeleider'")

    # 2. stages opnieuw opbouwen met foreign keys naar studenten/begeleiders
    op.create_table(
        'stages_nieuw',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('student_id', sa.Integer(), sa.ForeignKey('studenten.id', ondelete='SET NULL'), nullable=True),
        sa.Column('instelling_id', sa.Integer(), sa.ForeignKey('instellingen.id'), nullable=False),
        sa.Column('begeleider_id', sa.Integer(), sa.ForeignKey('begeleiders.id', ondelete='SET NULL'), nullable=True),
        sa.Column('cijfer', sa.Float(), nullable=True),
        sa.Column('periode', sa.String(50), nullable=False),
    )
    op.execute("""
        INSERT INTO stages_nieuw (id, student_id, instelling_id, begeleider_id, cijfer, periode)
        SELECT id,
               CASE WHEN student_id IN (SELECT id FROM studenten) THEN student_id END,
               instelling_id,
               CASE WHEN begeleider_id IN (SELECT id FROM begeleiders) THEN begeleider_id END,
               cijfer, periode
        FROM stages
    """)
    op.drop_table('stages')
    op.rename_table('stages_nieuw', 'stages')

    # 3. users wordt een puur inlogaccount (naam staat in studenten)
    op.create_table(
        'users_nieuw',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(120), nullable=False),
        sa.Column('username', sa.String(64), nullable=False),
        sa.Column('password_hash', sa.String(256), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('student_id', sa.Integer(), sa.ForeignKey('studenten.id', ondelete='CASCADE'),
                  nullable=True, unique=True),
    )
    op.execute("""
        INSERT INTO users_nieuw (id, email, username, password_hash, role, student_id)
        SELECT id, email, username, password_hash,
               CASE WHEN role = 'student' THEN 'student' ELSE 'admin' END,
               CASE WHEN role = 'student' THEN id END
        FROM users
        WHERE role IN ('student', 'docent', 'admin')
    """)
    op.drop_index('ix_users_email', table_name='users')
    op.drop_index('ix_users_username', table_name='users')
    op.drop_table('users')
    op.rename_table('users_nieuw', 'users')
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_username', 'users', ['username'], unique=True)

    # 4. interesses
    op.create_table(
        'interesses',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('stage_id', sa.Integer(), sa.ForeignKey('stages.id', ondelete='CASCADE'), nullable=False),
        sa.Column('student_id', sa.Integer(), sa.ForeignKey('studenten.id', ondelete='SET NULL'), nullable=True),
        sa.Column('naam', sa.String(120), nullable=False),
        sa.Column('email', sa.String(120), nullable=False),
        sa.Column('motivatie', sa.Text(), nullable=True),
        sa.Column('aangemaakt_op', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_interesses_stage_id', 'interesses', ['stage_id'])

    # 5. views
    for sql in VIEWS.values():
        op.execute(sql)


def downgrade():
    raise NotImplementedError(
        'Deze datamigratie is niet automatisch terug te draaien. Zet een back-up van data.sqlite terug.'
    )
