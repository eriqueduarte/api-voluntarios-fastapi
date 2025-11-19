# main.py
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum

# --- ENUMS (Para opções fixas) ---
class Disponibilidade(str, Enum):
    """Opções fixas de disponibilidade para voluntário."""
    manhã = "Manhã"
    tarde = "Tarde"
    noite = "Noite"
    integral = "Integral"
    fins_de_semana = "Fins de Semana"

class StatusVoluntario(str, Enum):
    """Status para controle de estado e soft delete."""
    ativo = "Ativo"
    em_analise = "Em Análise"
    inativo = "Inativo" # Usado para Soft Delete

# --- INSTANCIAÇÃO DA API ---
app = FastAPI(
    title="Sistema de Gerenciamento de Voluntários",
    description="API CRUD para cadastro e gestão de voluntários."
)

# --- FAKE DATABASE (Mock DB) ---
voluntarios_db: Dict[int, 'Voluntario'] = {}
next_id: int = 1 

# --- SCHEMAS/MODELS Pydantic ---

# 1. Modelo de Criação (Dados de Entrada - POST)
class VoluntarioCreate(BaseModel):
    nome: str = Field(min_length=3, description="Nome completo do voluntário.")
    email: EmailStr # Validação de formato de email
    telefone: str = Field(min_length=8, description="Telefone de contato.")
    cargo_pretendido: str = Field(min_length=3, description="Cargo ou área de interesse.")
    disponibilidade: Disponibilidade
    
# 2. Modelo de Atualização (Dados de Atualização - PUT)
class VoluntarioUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=3)
    telefone: Optional[str] = Field(None, min_length=8)
    cargo_pretendido: Optional[str] = Field(None, min_length=3)
    disponibilidade: Optional[Disponibilidade] = None
    status: Optional[StatusVoluntario] = None
    
# 3. Modelo de Saída (Objeto Completo)
class Voluntario(VoluntarioCreate):
    id: int
    data_inscricao: datetime
    status: StatusVoluntario = StatusVoluntario.em_analise
    
    # Configuração Pydantic V2 (Resolve o Warning)
    model_config = ConfigDict(from_attributes=True) 

# 4. Modelo de Resposta para Paginação (Inclui Metadados)
class VoluntariosResponse(BaseModel):
    total_itens: int = Field(description="Contagem total de voluntários ativos/em análise (ignorando paginação).")
    dados: List[Voluntario] = Field(description="A lista de voluntários paginada.")


# --- ENDPOINTS CRUD ---

# POST /voluntarios - Cadastrar novo voluntário
@app.post("/voluntarios", response_model=Voluntario, status_code=status.HTTP_201_CREATED)
def cadastrar_voluntario(voluntario_data: VoluntarioCreate):
    """Cadastra um novo voluntário e valida a unicidade do email."""
    global next_id
    
    # Validação de email único
    for vol in voluntarios_db.values():
        if vol.email == voluntario_data.email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email já cadastrado."
            )

    # Criação do objeto Voluntario
    voluntario = Voluntario(
        id=next_id,
        data_inscricao=datetime.now(),
        status=StatusVoluntario.em_analise,
        **voluntario_data.model_dump()
    )
    
    voluntarios_db[next_id] = voluntario
    next_id += 1
    
    return voluntario

# GET /voluntarios - Listar voluntários (com filtros, busca, paginação e contagem total)
@app.get("/voluntarios", response_model=VoluntariosResponse)
def listar_voluntarios(
    status_filtro: Optional[StatusVoluntario] = None,
    cargo_filtro: Optional[str] = None,
    disponibilidade_filtro: Optional[Disponibilidade] = None,
    search_term: Optional[str] = None,
    skip: int = 0,
    limit: int = 10
):
    """Lista voluntários com filtragem, busca, paginação e contagem total."""
    
    lista_filtrada = []
    
    if search_term:
        search_term = search_term.lower()
    
    for vol in voluntarios_db.values():
        # Exclui inativos da listagem padrão
        if vol.status == StatusVoluntario.inativo and status_filtro != StatusVoluntario.inativo:
            continue
            
        # Lógica de Busca por Termo
        match_term = True
        if search_term:
            data_to_search = f"{vol.nome} {vol.email} {vol.cargo_pretendido}".lower()
            if search_term not in data_to_search:
                match_term = False
        
        # Aplica Filtros Estáticos
        match_status = status_filtro is None or vol.status == status_filtro
        match_cargo = cargo_filtro is None or cargo_filtro.lower() in vol.cargo_pretendido.lower()
        match_disponibilidade = disponibilidade_filtro is None or vol.disponibilidade == disponibilidade_filtro
        
        if match_status and match_cargo and match_disponibilidade and match_term:
            lista_filtrada.append(vol)
            
    # Contagem total de itens (após filtros, antes da paginação)
    total_itens = len(lista_filtrada)
    
    # Aplica a Paginação
    dados_paginados = lista_filtrada[skip : skip + limit]
    
    # Retorna o objeto de resposta completo
    return VoluntariosResponse(total_itens=total_itens, dados=dados_paginados)


# GET /voluntarios/{id} - Buscar voluntário específico
@app.get("/voluntarios/{id}", response_model=Voluntario)
def buscar_voluntario(id: int):
    """Busca um voluntário específico pelo ID (exclui inativos)."""
    
    voluntario = voluntarios_db.get(id)
    
    if not voluntario or voluntario.status == StatusVoluntario.inativo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Voluntário com ID {id} não encontrado."
        )
        
    return voluntario


# PUT /voluntarios/{id} - Atualizar voluntário
@app.put("/voluntarios/{id}", response_model=Voluntario)
def atualizar_voluntario(id: int, update_data: VoluntarioUpdate):
    """Atualiza os dados de um voluntário existente."""
    
    if id not in voluntarios_db or voluntarios_db[id].status == StatusVoluntario.inativo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Voluntário com ID {id} não encontrado."
        )
        
    voluntario_existente = voluntarios_db[id]
    
    # Converte Pydantic para Dict, excluindo campos não definidos
    update_dict = update_data.model_dump(exclude_unset=True)
    
    # Atualiza o objeto em memória com os novos dados
    for key, value in update_dict.items():
        setattr(voluntario_existente, key, value)

    return voluntario_existente


# DELETE /voluntarios/{id} - Excluir voluntário (soft delete)
@app.delete("/voluntarios/{id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_voluntario(id: int):
    """Implementa o Soft Delete, marcando o voluntário como Inativo."""
    
    if id not in voluntarios_db or voluntarios_db[id].status == StatusVoluntario.inativo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Voluntário com ID {id} não encontrado para exclusão."
        )
        
    # Soft Delete: apenas muda o status
    voluntarios_db[id].status = StatusVoluntario.inativo
    
    return