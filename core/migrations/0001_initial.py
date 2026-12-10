import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Quadra',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=120)),
                ('modalidade', models.CharField(choices=[('futsal', 'Futsal'), ('sintetico', 'Campo sintético'), ('campo', 'Futebol de campo'), ('futevolei', 'Futevôlei')], max_length=20)),
                ('endereco', models.CharField(max_length=255)),
                ('cidade', models.CharField(max_length=120)),
                ('latitude', models.FloatField()),
                ('longitude', models.FloatField()),
                ('cadastrada_por', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Pelada',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('titulo', models.CharField(max_length=120)),
                ('modalidade', models.CharField(choices=[('futsal', 'Futsal'), ('sintetico', 'Campo sintético'), ('campo', 'Futebol de campo'), ('futevolei', 'Futevôlei')], max_length=20)),
                ('inicio', models.DateTimeField()),
                ('duracao_min', models.PositiveIntegerField(default=90)),
                ('max_times', models.PositiveIntegerField(default=2)),
                ('cancelada', models.BooleanField(default=False)),
                ('jogadores', models.ManyToManyField(blank=True, related_name='peladas', to=settings.AUTH_USER_MODEL)),
                ('organizador', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='peladas_organizadas', to=settings.AUTH_USER_MODEL)),
                ('quadra', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='core.quadra')),
            ],
            options={
                'ordering': ['inicio'],
            },
        ),
    ]
