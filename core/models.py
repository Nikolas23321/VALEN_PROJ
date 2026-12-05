from django.core.validators import MaxValueValidator, MinValueValidator
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

# Create your models here.

class Categoria(models.Model):
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)

    def __str__(self):
        return self.nome


class Casa(models.Model):
    numero = models.CharField(max_length=5)
    titulo = models.CharField(max_length=100)
    hospedes = models.PositiveIntegerField()
    quartos = models.PositiveIntegerField()
    localizacao = models.CharField(
        max_length=150,
        default="Litoral do Rio Grande do Norte"
    )
    descricao = models.TextField()
    imagem = models.ImageField(upload_to="casas/", blank=True, null=True)
    imagem_url = models.URLField("Ou URL da imagem", max_length=500, blank=True)
    ordem = models.PositiveIntegerField(default=1)
    destaque = models.BooleanField(default=False, verbose_name="Destaque na página inicial")

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="casas"
    )

    class Meta:
        ordering = ['ordem', 'numero']

    def __str__(self):
        return f"{self.numero} - {self.titulo}"

    @property
    def foto(self):
        if self.imagem:
            return self.imagem.url
        return self.imagem_url

    def verificarDisponibilidade(self, entrada, saida):
        return not self.reservas.exclude(status=Reserva.CANCELADA).filter(
            data_entrada__lt=saida,
            data_saida__gt=entrada,
        ).exists()


class Objetivo(models.Model):
    numero = models.CharField(max_length=5)
    titulo = models.CharField(max_length=100)
    descricao = models.TextField()
    ordem = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['ordem', 'numero']

    def __str__(self):
        return f"{self.numero} - {self.titulo}"

class Reserva(models.Model):
    PENDENTE = "pendente"
    CONFIRMADA = "confirmada"
    CANCELADA = "cancelada"
    STATUS = [
        (PENDENTE, "Pendente"),
        (CONFIRMADA, "Confirmada"),
        (CANCELADA, "Cancelada"),
    ]

    casa = models.ForeignKey(Casa, on_delete=models.PROTECT, related_name="reservas")
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservas"
    )
    data_entrada = models.DateField("Data de entrada")
    data_saida = models.DateField("Data de saída")
    quantidade_hospedes = models.PositiveIntegerField("Quantidade de hóspedes")
    nome_contato = models.CharField("Nome", max_length=100)
    email_contato = models.EmailField("E-mail")
    telefone_contato = models.CharField("Telefone", max_length=20)
    status = models.CharField(max_length=10, choices=STATUS, default=PENDENTE)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["data_entrada"]

    def __str__(self):
        return f"{self.casa} ({self.data_entrada} a {self.data_saida})"

    def validarDatas(self):
        return self.data_entrada >= timezone.localdate() and self.data_saida > self.data_entrada

    def validarHospedes(self):
        return 1 <= self.quantidade_hospedes <= self.casa.hospedes

    def verificarConflito(self):
        conflitos = self.casa.reservas.exclude(status=self.CANCELADA).exclude(pk=self.pk)
        return conflitos.filter(
            data_entrada__lt=self.data_saida,
            data_saida__gt=self.data_entrada,
        ).exists()

    def clean(self):
        if not (self.casa_id and self.data_entrada and self.data_saida):
            return
        if self.status == self.CANCELADA:
            return
        if self.data_saida <= self.data_entrada:
            raise ValidationError("A data de saída deve ser depois da data de entrada.")
        if self._state.adding and not self.validarDatas():
            raise ValidationError("A data de entrada não pode estar no passado.")
        if self.quantidade_hospedes is not None and not self.validarHospedes():
            raise ValidationError(f"Esta casa aceita de 1 a {self.casa.hospedes} hóspedes.")
        if self.verificarConflito():
            raise ValidationError("Esta casa já está reservada nesse período.")

class Avaliacao(models.Model):
    reserva = models.OneToOneField(Reserva, on_delete=models.CASCADE, related_name="avaliacao")
    nota = models.PositiveIntegerField(
        "Nota (1 a 5)", validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comentario = models.TextField("Comentário", blank=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.reserva} - nota {self.nota}"


class Pagamento(models.Model):
    FORMAS = [("pix", "Pix"), ("cartao", "Cartão"), ("dinheiro", "Dinheiro")]
    STATUS = [("pendente", "Pendente"), ("pago", "Pago"), ("estornado", "Estornado")]

    reserva = models.OneToOneField(Reserva, on_delete=models.CASCADE, related_name="pagamento")
    valor = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    forma = models.CharField(max_length=10, choices=FORMAS)
    status = models.CharField(max_length=10, choices=STATUS, default="pendente")
    data_pagamento = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"{self.reserva} - R$ {self.valor}"