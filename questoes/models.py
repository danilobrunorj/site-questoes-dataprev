from django.db import models
from django.contrib.auth.models import User

class Assunto(models.Model):
    nome = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.nome

class Prova(models.Model):
    titulo = models.CharField(max_length=300)
    assunto = models.ForeignKey(Assunto, on_delete=models.CASCADE, related_name='provas')
    ano = models.IntegerField(default=2026)
    banca = models.CharField(max_length=100, default='CESGRANRIO')

    def __str__(self):
        return f"{self.titulo} ({self.banca})"

class Questao(models.Model):
    prova = models.ForeignKey(Prova, on_delete=models.CASCADE, related_name='questoes')
    numero = models.IntegerField()
    enunciado = models.TextField()
    alternativa_a = models.TextField(default="A) ...")
    alternativa_b = models.TextField(default="B) ...")
    alternativa_c = models.TextField(default="C) ...")
    alternativa_d = models.TextField(default="D) ...")
    alternativa_e = models.TextField(default="E) ...", blank=True, null=True)
    gabarito = models.CharField(max_length=10)
    comentario = models.TextField()

    def __str__(self):
        return f"Questão {self.numero} - {self.prova.assunto.nome}"

class HistoricoSimulado(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    questao = models.ForeignKey(Questao, on_delete=models.CASCADE)
    acertou = models.BooleanField()
    respondido_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        status = "Acertou" if self.acertou else "Errou"
        return f"{self.user.username} - Q{self.questao.numero} ({status})"

class ProgressoSimulado(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    titulo_simulado = models.CharField(max_length=255, default="Simulado Personalizado")
    lista_ids_json = models.TextField()
    indice_atual = models.IntegerField(default=0)
    historico_ids_json = models.TextField(default="[]")
    ids_erros_json = models.TextField(default="[]")
    acertos = models.IntegerField(default=0)
    erros_cont = models.IntegerField(default=0)
    criado_em = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def __str__(self):
        return f"{self.titulo_simulado} - {self.usuario.username}"