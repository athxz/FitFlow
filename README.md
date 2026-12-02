# FitFlow – Plataforma de Gestão de Academia (protótipo AV2)

Protótipo funcional do trabalho AV2 de Arquitetura de Software.
Arquitetura: **monolítica em camadas** (rotas → services → repositories → banco), em Python/Flask.
A documentação completa está em `docs/FitFlow_Arquitetura_AV2.pdf`.

## O que o sistema faz
| Requisito | Funcionalidade |
|---|---|
| RF01 | Login com 3 perfis: administrador, instrutor e aluno |
| RF02 | Cadastro, edição, busca e inativação de alunos (CPF validado) |
| RF03 | Cadastro e listagem de planos |
| RF04 | Contratação de plano com pagamento simulado (cartão final 0000 é recusado) |
| RF05 | Cadastro de aulas com instrutor e capacidade |
| RF06 | Reserva e cancelamento de vaga (bloqueia aula lotada e assinatura vencida) |
| RF07 | Check-in de frequência (bloqueia assinatura vencida e check-in duplicado no dia) |
| RF09 | Relatório de frequência por período |
| RF10 | Notificações por e-mail **simuladas** (ficam registradas no log) |

## Rodar no seu computador
Pré-requisito: Python 3.9 ou superior.

```bash
# 1. entre na pasta do projeto
cd fitflow

# 2. crie e ative o ambiente virtual
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac / Linux

# 3. instale as dependências
pip install -r requirements.txt

# 4. rode
python app.py
```
Abra **http://127.0.0.1:5000**. Na primeira execução o banco (`fitflow.db`) é criado
e preenchido com dados de demonstração.

Se `pip install` falhar no `psycopg2-binary` (só é usado na nuvem), instale o essencial local:
`pip install Flask tzdata`.

### Contas de demonstração
| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | admin@fitflow.com | admin123 |
| Instrutor | instrutor@fitflow.com | instrutor123 |
| Aluno (com plano) | aluno@fitflow.com | aluno123 |
| Aluno (sem plano) | carla@fitflow.com | aluno123 |

Para recomeçar do zero, apague o arquivo `fitflow.db` e rode de novo.

## Testes automáticos
```bash
python -m unittest discover -s tests -t . -v
```
Cobrem as regras dos critérios de aceitação (US01 a US08), permissões por perfil e proteção CSRF.

## Roteiro para os prints (seção 10 do PDF)
Os 9 prints já estão prontos em `docs/prints/` e no PDF. Para refazê-los você mesmo, siga o roteiro:
1. **Login** (print 1): tela de login.
2. **Alunos** (print 2): entre como admin, cadastre um aluno e mostre a listagem.
3. **Planos/contratação** (print 3): admin → Assinaturas → contrate um plano para a Carla (primeiro com cartão `4111 1111 1111 0000` para mostrar a recusa; depois com Pix).
4. **Aulas** (print 4): admin ou instrutor → Aulas → crie uma aula.
5. **Reserva** (print 5): entre como aluno@fitflow.com → Aulas → reserve Yoga; tente "Funcional (turma reduzida)" para mostrar "Aula lotada".
6. **Check-in** (print 6): como aluno → Check-in.
7. **Relatório** (print 7): como admin → Relatório.

## Publicar na nuvem (Render)
1. Envie o projeto para um repositório no GitHub.
2. No Render: **New → PostgreSQL**; copie a **Internal Database URL**.
3. No Render: **New → Web Service**, conecte o repositório e configure:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Environment Variables:
     - `DATABASE_URL` = a URL copiada do banco
     - `SECRET_KEY` = um texto longo e aleatório
     - `SESSION_COOKIE_SECURE` = `1`
4. Faça o deploy. As tabelas e os dados de demonstração são criados automaticamente no primeiro acesso.
5. Teste online: login, reserva, check-in e se os dados continuam depois de recarregar.

Observações: mantenha 1 worker do gunicorn (padrão). Para uso real, defina `AUTO_SEED=0` e
`SHOW_DEMO_HINT=0` depois do primeiro deploy.

## Estrutura
```
app.py            aplicação Flask (objeto "app")
config.py         configuração por variáveis de ambiente
database.py       conexão SQLite (local) / PostgreSQL (nuvem)
seed.py           dados de demonstração
models/           esquema do banco (entidades)
repositories/     camada de acesso a dados
services/         camada de negócio (regras)
routes/           camada de apresentação (rotas Flask)
adapters/         pagamento simulado e e-mail simulado
templates/ static/  telas e estilo
tests/            testes automáticos
docs/             documento de arquitetura (PDF)
```
