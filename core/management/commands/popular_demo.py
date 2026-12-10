from datetime import datetime, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Pelada, Quadra

NOMES = [
    "Pedro Maia", "João Maia", "Pedro Barbosa", "Lucas Andrade", "Rafael Costa",
    "Bruno Lima", "Gabriel Souza", "Matheus Rocha", "Thiago Alves", "Felipe Nunes",
    "Diego Martins", "André Ribeiro", "Caio Ferreira", "Vitor Gomes", "Igor Santos",
    "Ana Clara", "Beatriz Melo", "Carla Duarte", "Juliana Reis", "Larissa Prado",
]


def email_do_nome(nome):
    trocas = {"ã": "a", "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ç": "c"}
    email = nome.lower().replace(" ", ".")
    for letra, nova in trocas.items():
        email = email.replace(letra, nova)
    return email + "@email.com"


def dia(dias, hora, minuto=0):
    hoje = datetime.now().replace(hour=hora, minute=minuto, second=0, microsecond=0)
    return hoje + timedelta(days=dias)


class Command(BaseCommand):
    help = "Apaga os dados e cria usuários, quadras e peladas de exemplo."

    def handle(self, *args, **options):
        Pelada.objects.all().delete()
        Quadra.objects.all().delete()
        User.objects.filter(is_superuser=False).delete()

        usuarios = []
        for nome in NOMES:
            email = email_do_nome(nome)
            u = User.objects.create_user(username=email, email=email, password="futup123", first_name=nome)
            usuarios.append(u)

        central = Quadra.objects.create(nome="Quadra Central", modalidade="futsal", endereco="SQN 208, Bloco A",
                                        cidade="Brasília", latitude=-15.7801, longitude=-47.8829, cadastrada_por=usuarios[0])
        arena = Quadra.objects.create(nome="Arena Society Norte", modalidade="sintetico", endereco="SGAN 910, Conjunto B",
                                      cidade="Brasília", latitude=-15.7562, longitude=-47.8851, cadastrada_por=usuarios[1])
        parque = Quadra.objects.create(nome="Campo do Parque", modalidade="campo", endereco="Parque da Cidade, Estacionamento 9",
                                       cidade="Brasília", latitude=-15.8016, longitude=-47.9065, cadastrada_por=usuarios[2])
        areia = Quadra.objects.create(nome="Areia do Lago", modalidade="futevolei", endereco="SCES Trecho 2",
                                      cidade="Brasília", latitude=-15.8155, longitude=-47.8672, cadastrada_por=usuarios[0])
        ginasio = Quadra.objects.create(nome="Ginásio Taguatinga", modalidade="futsal", endereco="QNB 12, Área Especial",
                                        cidade="Taguatinga", latitude=-15.8320, longitude=-48.0570, cadastrada_por=usuarios[3])
        Quadra.objects.create(nome="Society Águas Claras", modalidade="sintetico", endereco="Rua 12 Norte, Lote 4",
                              cidade="Águas Claras", latitude=-15.8366, longitude=-48.0263, cadastrada_por=usuarios[4])

        p1 = Pelada.objects.create(titulo="Pelada de sábado", modalidade="futsal", quadra=central, inicio=dia(2, 16),
                                   duracao_min=90, max_times=4, organizador=usuarios[0])
        p1.jogadores.add(*usuarios[0:12])

        p2 = Pelada.objects.create(titulo="Racha da quinta", modalidade="sintetico", quadra=arena, inicio=dia(4, 19, 30),
                                   duracao_min=90, max_times=2, organizador=usuarios[1])
        p2.jogadores.add(*usuarios[1:15])

        p3 = Pelada.objects.create(titulo="Futebol de domingo", modalidade="campo", quadra=parque, inicio=dia(5, 9),
                                   duracao_min=120, max_times=2, organizador=usuarios[2])
        p3.jogadores.add(*usuarios[2:17])

        p4 = Pelada.objects.create(titulo="Futevôlei na orla", modalidade="futevolei", quadra=areia, inicio=dia(30, 7, 30),
                                   duracao_min=60, max_times=4, organizador=usuarios[0])
        p4.jogadores.add(usuarios[0], usuarios[15], usuarios[16])

        p5 = Pelada.objects.create(titulo="Fut de terça", modalidade="futsal", quadra=ginasio, inicio=dia(6, 20),
                                   duracao_min=60, max_times=3, organizador=usuarios[3])
        p5.jogadores.add(*usuarios[3:10])

        p6 = Pelada.objects.create(titulo="Pelada cancelada", modalidade="futsal", quadra=central, inicio=dia(3, 18),
                                   duracao_min=60, max_times=2, organizador=usuarios[0], cancelada=True)
        p6.jogadores.add(usuarios[0])

        self.stdout.write("Pronto: 20 usuários, 6 quadras e 6 peladas. Senha de todos: futup123")
