"""CLI-commando's: `flask --app app.py seed` vult een lege database met demodata."""
import click

from eindopdracht import app, db
from eindopdracht.models import Begeleider, Instelling, Stage, Student, User


@app.cli.command('seed')
def seed():
    """Vul een lege database met voorbeeldgegevens (na `flask db upgrade`)."""
    if Instelling.query.first():
        click.echo('Database bevat al gegevens; seed overgeslagen.')
        return

    instellingen = [Instelling(naam=n, soort=s) for n, s in [
        ('Hanze', 'ICT'), ('Gilde', 'ICT'), ('Google', 'marketing'), ('Apple', 'marketing'),
        ('Albert Heijn', 'marketing'), ('Nvidia', 'ICT'), ('AMD', 'ICT')]]
    begeleiders = [Begeleider(voornaam='Sem', achternaam='de Boer'),
                   Begeleider(voornaam='Lotte', achternaam='Jansen')]
    jim = Student(voornaam='Jim', achternaam='Bakker')
    milan = Student(voornaam='Milan', achternaam='Visser')
    db.session.add_all(instellingen + begeleiders + [jim, milan])
    db.session.add_all([
        User(email='admin@stageportaal.nl', username='admin', password='admin123', role='admin'),
        User(email='jim@student.nl', username='jim', password='student123', student=jim),
        User(email='milan@student.nl', username='milan', password='student123', student=milan),
    ])
    db.session.add_all([
        Stage(instelling=instellingen[0], student=jim, begeleider=begeleiders[0],
              periode='Semester 1 2026', cijfer=7.5),
        Stage(instelling=instellingen[3], student=milan, begeleider=begeleiders[1], periode='Semester 3 2026'),
        Stage(instelling=instellingen[4], periode='Semester 3 2026'),
        Stage(instelling=instellingen[5], begeleider=begeleiders[0], periode='Semester 5 2027'),
        Stage(instelling=instellingen[6], periode='Semester 6 2027'),
    ])
    db.session.commit()
    click.echo('Demodata toegevoegd. Admin: admin@stageportaal.nl / admin123')
