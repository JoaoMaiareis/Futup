from datetime import date

from django import forms

from core import regras, services

MODALIDADE_CHOICES = [(k, v["nome"]) for k, v in regras.MODALIDADES.items()]


class LoginForm(forms.Form):
    email = forms.EmailField(label="E-mail")
    senha = forms.CharField(label="Senha", widget=forms.PasswordInput)


class CadastroForm(forms.Form):
    nome = forms.CharField(label="Nome", max_length=150)
    email = forms.EmailField(label="E-mail")
    cidade = forms.CharField(label="Cidade", max_length=120)
    senha = forms.CharField(label="Senha", min_length=8, widget=forms.PasswordInput,
                            help_text="Pelo menos 8 caracteres.")
    senha2 = forms.CharField(label="Confirme a senha", widget=forms.PasswordInput)

    def clean(self):
        dados = super().clean()
        if dados.get("senha") and dados.get("senha") != dados.get("senha2"):
            self.add_error("senha2", "As senhas não conferem.")
        return dados


class PerfilForm(forms.Form):
    nome = forms.CharField(label="Nome", max_length=150)
    cidade = forms.CharField(label="Cidade", max_length=120)


class PeladaForm(forms.Form):
    titulo = forms.CharField(label="Nome da pelada", max_length=120)
    modalidade = forms.ChoiceField(label="Modalidade", choices=MODALIDADE_CHOICES)
    quadra_id = forms.TypedChoiceField(label="Quadra", coerce=int)
    data = forms.DateField(label="Data", widget=forms.DateInput(attrs={"type": "date"}))
    hora = forms.TimeField(label="Horário", widget=forms.TimeInput(attrs={"type": "time"}))
    duracao_min = forms.IntegerField(label="Duração (min)", min_value=15, max_value=300, initial=90)
    max_times = forms.IntegerField(label="Número máximo de times", min_value=1, max_value=7, initial=5)
    distribuicao = forms.ChoiceField(
        label="Formação dos times", widget=forms.RadioSelect, initial="sorteio",
        choices=[("sorteio", "Times sorteados"), ("livre", "Times livres")],
    )
    vou_jogar = forms.BooleanField(label="Também vou jogar", required=False, initial=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["quadra_id"].choices = [("", "Selecione a quadra")] + [
            (q["id"], f"{q['nome']} — {q['cidade']}") for q in services.listar_quadras()
        ]
        self.fields["data"].widget.attrs["min"] = date.today().isoformat()

    def clean(self):
        dados = super().clean()
        mod = regras.MODALIDADES.get(dados.get("modalidade"))
        if mod and dados.get("max_times") and dados["max_times"] > mod["max_times"]:
            self.add_error("max_times", f"{mod['nome']} aceita no máximo {mod['max_times']} times.")
        quadra = services.obter_quadra(dados["quadra_id"]) if dados.get("quadra_id") else None
        if quadra and mod and quadra["modalidade"] != dados["modalidade"]:
            self.add_error("quadra_id", f"Esta quadra é de {quadra['modalidade_nome']}.")
        return dados


class QuadraForm(forms.Form):
    nome = forms.CharField(label="Nome da quadra", max_length=120)
    modalidade = forms.ChoiceField(label="Modalidade", choices=MODALIDADE_CHOICES,
                                   help_text="Cada quadra serve a um único tipo de pelada.")
    cidade = forms.CharField(label="Cidade", max_length=120)
    endereco = forms.CharField(label="Endereço", max_length=255)
    lat = forms.FloatField(label="Latitude", min_value=-90, max_value=90,
                           widget=forms.NumberInput(attrs={"step": "0.000001"}))
    lon = forms.FloatField(label="Longitude", min_value=-180, max_value=180,
                           widget=forms.NumberInput(attrs={"step": "0.000001"}))


class ResultadoForm(forms.Form):
    gols_a = forms.IntegerField(min_value=0, max_value=99)
    gols_b = forms.IntegerField(min_value=0, max_value=99)
