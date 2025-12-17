# 📚 Sistema de Gerenciamento de Voluntários (FastAPI CRUD)

Este projeto implementa uma **API RESTful** completa para gerenciar o cadastro de voluntários, utilizando o framework **FastAPI** e o gerenciador de pacotes **Poetry**. Todos os requisitos avançados de validação, filtragem, busca e paginação foram implementados e testados.

---

## 🛠️ Funcionalidades Principais

| Recurso | Descrição |
| :--- | :--- |
| **CRUD Completo** | Rotas para criação, leitura, atualização e exclusão. |
| **Soft Delete** | A exclusão de um voluntário apenas muda seu `status` para `inativo`. |
| **Validação** | E-mail único (Conflito 409) e validação de `min_length` para strings. |
| **Busca Avançada** | Rota `/voluntarios` suporta filtros estáticos e **busca por termo livre** (`search_term`). |
| **Paginação** | A listagem suporta parâmetros `skip` e `limit` e retorna a **contagem total** de itens (`total_itens`). |
| **Atualização Inteligente** | Rota `PUT` suporta atualização parcial (somente os campos fornecidos são alterados). |
| **Testes** | Cobertura completa de testes de integração usando **Pytest** (6 testes). |

---

## ⚙️ Instalação e Configuração

Para rodar este projeto localmente, siga os passos abaixo.

### Pré-requisitos

* **Python** (Versão 3.10+ recomendada)
* **Poetry** (Instalador de pacotes e gerenciador de ambiente virtual)

### 1. Navegar para a Pasta do Projeto

Certifique-se de que está na pasta `PASTA DO PROJETO`.

### 2. Instalar as Dependências

O Poetry instalará todas as dependências necessárias (FastAPI, Uvicorn, Pytest) em um ambiente virtual isolado.

```bash
poetry install

### 🧠 Decisões Técnicas Importantes

1.  **Fake Database (Lista/Dicionário em Memória):**
    * Utilizamos um dicionário Python (`voluntarios_db`) e uma variável global (`next_id`) para simular o banco de dados. Essa abordagem atende ao requisito de simplicidade e evita a necessidade de configurar um DB persistente, focando na lógica de negócio do FastAPI.
2.  **Soft Delete:**
    * Em vez de excluir registros permanentemente, implementamos o **Soft Delete** alterando o campo `status` para `inativo` (usando o `Enum` `StatusVoluntario`). Isso preserva o histórico de dados e é um padrão comum em APIs de produção.
3.  **Paginação e Metadados:**
    * A rota de listagem (`GET /voluntarios`) retorna um modelo (`VoluntariosResponse`) que encapsula a lista paginada (`dados`) e a **Contagem Total de Itens** (`total_itens`). Isso permite que o frontend construa a interface de navegação sabendo o universo total de dados filtrados, independentemente do `limit`.
4.  **Isolamento de Testes:**
    * O Pytest usa uma *fixture* (`clean_db`) com escopo `autouse=True` para garantir que o banco de dados em memória (`voluntarios_db`) seja esvaziado e o contador de ID (`main.next_id`) seja resetado antes de cada teste. Isso garante que os testes sejam **isolados** e **confiáveis**.

    # Sistema de Gerenciamento de Voluntários (FastAPI)

Este projeto é uma API para cadastro e gestão de voluntários, desenvolvida para demonstrar habilidades em Python, FastAPI e gerenciamento de dependências com Poetry.

## 🛠️ Tecnologias e Decisões Técnicas
- **FastAPI**: Framework moderno para alta performance.
- **Pydantic V2**: Validação rigorosa de dados e esquemas.
- **Poetry**: Gerenciador de dependências e ambientes virtuais (Substituindo o padrão PEP 621 pelo formato nativo `[tool.poetry]`).
- **Soft Delete**: Implementado via status `Inativo` para preservar integridade de dados.
- **Singleton Mock DB**: Banco de dados em memória para agilidade nos testes.

## 🚀 Como Instalar e Rodar

### 1. Pré-requisitos
Certifique-se de ter o Python 3.10+ e o Poetry instalados:
```bash
pip install poetry