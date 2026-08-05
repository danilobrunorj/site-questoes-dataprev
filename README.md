Markdown
# 🎯 Plataforma de Simulados Dataprev & Ambientes de Estudo (Lofi)

> Uma aplicação web full-stack desenvolvida em **Python/Django** para suporte a estudos focados em editais de tecnologia de grandes órgãos públicos (com foco em Dataprev), integrando simulados de questões e ferramentas de produtividade.

## 🔗 Acesse a Aplicação em Produção
* **Link no ar (PythonAnywhere):** [https://gestaodatacentertecto.pythonanywhere.com/](https://gestaodatacentertecto.pythonanywhere.com/)

## 💡 Sobre o Projeto
Este projeto foi idealizado para resolver um problema real de concurseiros da área de TI: centralizar a prática de questões de provas anteriores unindo-a a um ambiente de foco otimizado. A arquitetura foi pensada para organizar conteúdos técnicos complexos de forma modular, permitindo o estudo direcionado por matérias cobradas em editais públicos federais.

## 🛠️ Tecnologias e Arquitetura
O sistema foi construído utilizando ferramentas consolidadas no mercado de desenvolvimento backend:
* **Linguagem:** Python 3.x
* **Framework Web:** Django (MVT, ORM, Admin Panel)
* **Banco de Dados:** SQLite (Desenvolvimento)
* **Controle de Versão:** Git & GitHub
* **Deploy & Hospedagem:** PythonAnywhere
* **Front-end:** HTML5, CSS3 / Estilização responsiva com foco em produtividade (Lofi)

## 📚 Módulos de Estudo Integrados na Plataforma
O sistema gerencia e estrutura conteúdos cobrados nas disciplinas essenciais de editais de TI, tais como:
* **Infraestrutura e Redes:** Redes de Computadores e Arquitetura de Computadores.
* **Dados e Engenharia:** Banco de Dados e Engenharia de Software.
* **Governança e Gestão:** Governança e Gestão de TI (ITIL/COBIT).
* **Inovação e Segurança:** Inteligência Artificial, Legislação de Segurança da Informação e LGPD.

## ⚙️ Como Executar o Projeto Localmente
Se você deseja testar ou rodar a aplicação na sua máquina, siga os passos abaixo:

1. Clone o repositório: `git clone https://github.com/danilobrunorj/site-questoes-dataprev.git` e entre na pasta `cd site-questoes-dataprev`
2. Crie e ative um ambiente virtual (`python -m venv venv` e ative com `venv\Scripts\activate` no Windows ou `source venv/bin/activate` no Linux/Mac)
3. Instale as dependências executando `pip install -r requirements.txt`
4. Execute as migrações do banco de dados com `python manage.py migrate`
5. Inicie o servidor de desenvolvimento com `python manage.py runserver`
6. Acesse no navegador através do endereço: `http://127.0.0.1:8000/`

## 👨‍💻 Autor
Desenvolvido por **Danilo Bruno Sampaio**  
* Analista de TI & Desenvolvedor Python/Django.  
* [GitHub](https://github.com/danilobrunorj)
