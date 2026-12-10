from datetime import datetime

from django import forms
from django.contrib.auth.models import User

from core.models import MAXIMO_DE_TIMES, Pelada, Quadra


class LoginForm(forms.Form):
    email = forms.EmailField(label="E-mail")
    senha = forms.CharField(label="Senha", widget=forms.PasswordInput)


class CadastroForm(forms.Form):
    nome = forms.CharField(label="Nome", max_length=150)
    email = forms.EmailField(label="E-mail")
    senha = forms.CharField(label="Senha", min_length=8, widget=forms.PasswordInput)
    senha2 = forms.CharField(label="Confirme a senha", widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("Já existe uma conta com esse e-mail.")
        return email

    def clean(self):
        dados = super().clean()
        if dados.get("senha") != dados.get("senha2"):
            self.add_error("senha2", "As senhas não conferem.")
        return dados


class PerfilForm(forms.Form):
    nome = forms.CharField(label="Nome", max_length=150)


class PeladaForm(forms.ModelForm):
    class Meta:
        model = Pelada
        fields = ["titulo", "modalidade", "quadra", "inicio", "duracao_min", "max_times"]
        labels = {
            "titulo": "Nome da pelada",
            "modalidade": "Modalidade",
            "quadra": "Quadra",
            "inicio": "Data e horário",
            "duracao_min": "Duração (minutos)",
            "max_times": "Número de times",
        }
        widgets = {
            "inicio": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def clean(self):
        dados = super().clean()
        modalidade = dados.get("modalidade")
        quadra = dados.get("quadra")
        inicio = dados.get("inicio")
        max_times = dados.get("max_times")

        if quadra and modalidade and quadra.modalidade != modalidade:
            self.add_error("quadra", "Essa quadra não é dessa modalidade.")
        if modalidade and max_times:
            limite = MAXIMO_DE_TIMES[modalidade]
            if max_times < 2 or max_times > limite:
                self.add_error("max_times", "Escolha de 2 a " + str(limite) + " times.")
        if inicio and inicio < datetime.now():
            self.add_error("inicio", "A pelada precisa ser numa data futura.")
        return dados


class QuadraForm(forms.ModelForm):
    class Meta:
        model = Quadra
        fields = ["nome", "modalidade", "cidade", "endereco", "latitude", "longitude"]
        labels = {"nome": "Nome da quadra", "endereco": "Endereço"}

    def clean(self):
        dados = super().clean()
        endereco = dados.get("endereco")
        cidade = dados.get("cidade")
        latitude = dados.get("latitude")
        longitude = dados.get("longitude")

        if endereco and cidade and latitude is not None and longitude is not None:
            parecidas = Quadra.objects.filter(endereco__iexact=endereco, cidade__iexact=cidade)
            for q in parecidas:
                if abs(q.latitude - latitude) < 0.0005 and abs(q.longitude - longitude) < 0.0005:
                    raise forms.ValidationError("Essa quadra já está cadastrada: " + q.nome + ".")
        return dados
