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