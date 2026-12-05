# Valen

## Sobre o projeto
Sistema web de uma agência de aluguel de casas de praia no litoral do Rio Grande do Norte.

## Funcionalidades
- Páginas inicial, casas de praia e sobre
- Busca, filtros e paginação das casas
- Janela com os detalhes de cada casa
- Cadastro, login e logout
- Cadastro, edição e exclusão de casas (administrador e grupo Editores)
- Reserva por datas, com validação de hóspedes e conflitos
- Consulta das próprias reservas
- Calendário de disponibilidade das casas
- Avaliação da estadia
- Gestão de pagamentos pelo painel administrativo
- Imagem da casa por upload ou URL

## Tecnologias
Python, Django, SQLite, HTML, CSS, JavaScript, Git e GitHub

## Como rodar
Requer Python 3.12 ou superior.

```bash
git clone https://github.com/Nikolas23321/VALEN_PROJ.git
cd VALEN_PROJ
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install Pillow
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Acesse http://127.0.0.1:8000/. Em `/admin`, cadastre ao menos uma categoria antes de criar casas. Para permitir que outro usuário gerencie casas, crie o grupo `Editores` e adicione-o a ele.

## Integrantes
- Ketelly
- Níkolas