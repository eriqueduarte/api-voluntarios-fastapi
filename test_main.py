# test_main.py

import pytest
from fastapi.testclient import TestClient
import main 
from main import app, voluntarios_db, StatusVoluntario 

# Cria uma instância do cliente de teste
client = TestClient(app)

# Fixture para limpar o estado global antes de CADA teste
@pytest.fixture(autouse=True)
def clean_db():
    """Limpa o DB (dicionário) e reseta o contador de ID global."""
    voluntarios_db.clear()
    main.next_id = 1 
    
# --- Teste 1: Criar Voluntário Válido ---
def test_criar_voluntario_valido():
    """Deve criar voluntário com dados válidos e retornar status 201."""
    response = client.post(
        "/voluntarios",
        json={
            "nome": "João Teste",
            "email": "joao.teste@exemplo.com",
            "telefone": "991234567",
            "cargo_pretendido": "Marketing",
            "disponibilidade": "Integral"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["nome"] == "João Teste"
    assert data["id"] == 1 

# --- Teste 2: Não Permitir Email Duplicado ---
def test_nao_permitir_email_duplicado():
    """Não deve permitir cadastro com email duplicado e deve retornar 409 (Conflict)."""
    voluntario_data = {
        "nome": "Maria Duplicada",
        "email": "maria.duplicada@exemplo.com",
        "telefone": "998765432",
        "cargo_pretendido": "Recursos Humanos",
        "disponibilidade": "Manhã"
    }
    
    client.post("/voluntarios", json=voluntario_data)
    response = client.post("/voluntarios", json=voluntario_data)
    
    assert response.status_code == 409
    assert "Email já cadastrado" in response.json()["detail"]
    
# --- Teste 3: Soft Delete e Não Encontrado ---
def test_soft_delete_e_nao_encontrado():
    """Deve aplicar soft delete e o voluntário não deve mais ser encontrado na busca."""
    
    response = client.post(
        "/voluntarios",
        json={
            "nome": "Pedro Deletar Teste",
            "email": "pedro.deletar@exemplo.com",
            "telefone": "990000000",
            # >>> CORREÇÃO AQUI: Adicionando um caractere ao cargo <<<
            "cargo_pretendido": "T.I.", # Ou "Tech" ou "Desenvolvimento"
            "disponibilidade": "Tarde"
        }
    )
    assert response.status_code == 201
    vol_id = response.json()["id"]

    delete_response = client.delete(f"/voluntarios/{vol_id}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/voluntarios/{vol_id}")
    assert get_response.status_code == 404

# --- Teste 4: Busca por Termo Livre e Contagem ---
def test_busca_por_termo():
    """Deve retornar voluntários que contenham o termo de busca no nome, email ou cargo, e ter contagem correta."""
    
    # Cria voluntários de teste
    vol1_id = client.post("/voluntarios", json={
        "nome": "Carla Analista",
        "email": "carla.a@empresa.com",
        "telefone": "111111111",
        "cargo_pretendido": "Analista de Dados",
        "disponibilidade": "Integral"
    }).json()["id"]

    vol2_id = client.post("/voluntarios", json={
        "nome": "Bruno Marketing",
        "email": "bruno.mkt@empresa.com",
        "telefone": "222222222",
        "cargo_pretendido": "Marketing Digital",
        "disponibilidade": "Manhã"
    }).json()["id"]
    
    # 2. Busca por um termo no nome/cargo
    response_nome = client.get("/voluntarios?search_term=Analista")
    assert response_nome.status_code == 200
    assert response_nome.json()["total_itens"] == 1 
    assert len(response_nome.json()["dados"]) == 1 
    assert response_nome.json()["dados"][0]["id"] == vol1_id

    # 3. Busca por um termo no email
    response_email = client.get("/voluntarios?search_term=bruno.mkt")
    assert response_email.status_code == 200
    assert response_email.json()["total_itens"] == 1 
    assert len(response_email.json()["dados"]) == 1 
    assert response_email.json()["dados"][0]["id"] == vol2_id
    
    # 4. Busca que deve retornar ambos
    response_geral = client.get("/voluntarios?search_term=empresa")
    assert response_geral.status_code == 200
    assert response_geral.json()["total_itens"] == 2 
    assert len(response_geral.json()["dados"]) == 2 

# --- Teste 5: Atualização Parcial (PUT) ---
def test_atualizacao_parcial():
    """Deve atualizar apenas o campo fornecido (nome), mantendo o email original."""
    
    original_data = {
        "nome": "Alice Original",
        "email": "alice.original@empresa.com",
        "telefone": "333333333",
        "cargo_pretendido": "RH Junior",
        "disponibilidade": "Manhã"
    }
    response_post = client.post("/voluntarios", json=original_data)
    vol_id = response_post.json()["id"]
    
    update_data = {
        "nome": "Alice Nova",
        "status": StatusVoluntario.ativo
    }
    response_put = client.put(f"/voluntarios/{vol_id}", json=update_data)
    
    assert response_put.status_code == 200
    updated_vol = response_put.json()
    
    assert updated_vol["nome"] == "Alice Nova"
    assert updated_vol["status"] == StatusVoluntario.ativo
    assert updated_vol["email"] == original_data["email"] 

# --- Teste 6: Paginação da Listagem e Contagem ---
def test_paginacao_listagem():
    """Deve listar apenas o número correto de itens com base em skip e limit, com contagem total correta."""
    
    # Cria 5 voluntários para garantir que haja dados suficientes
    for i in range(5):
        client.post("/voluntarios", json={
            "nome": f"Voluntário {i}",
            "email": f"vol{i}@paginacao.com",
            "telefone": f"44444444{i}",
            "cargo_pretendido": "Geral",
            "disponibilidade": "Integral"
        })
        
    # 1. Teste limite (deve retornar 2 itens)
    response_limit = client.get("/voluntarios?limit=2")
    assert response_limit.status_code == 200
    assert response_limit.json()["total_itens"] == 5 
    assert len(response_limit.json()["dados"]) == 2 
    
    # 2. Teste skip (deve pular os 2 primeiros e retornar os 3 restantes)
    response_skip = client.get("/voluntarios?skip=2&limit=5")
    assert response_skip.status_code == 200
    assert response_skip.json()["total_itens"] == 5 
    assert len(response_skip.json()["dados"]) == 3 
    
    # Verifica se o primeiro item do skip=2 é o Voluntário 2
    assert response_skip.json()["dados"][0]["nome"] == "Voluntário 2"