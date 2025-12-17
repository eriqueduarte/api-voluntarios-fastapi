from fastapi import FastAPI, HTTPException, status, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum

# --- ENUMS ---
class Disponibilidade(str, Enum):
    manha = "Manhã"
    tarde = "Tarde"
    noite = "Noite"
    integral = "Integral"
    fins_de_semana = "Fins de Semana"

class StatusVoluntario(str, Enum):
    ativo = "Ativo"
    em_analise = "Em Análise"
    inativo = "Inativo"

# --- INSTANCIAÇÃO ---
app = FastAPI(
    title="Sistema de Gerenciamento de Voluntários",
    description="API CRUD para cadastro e gestão de voluntários.",
    version="1.1.0"
)

# --- HANDLER DE ERRO CUSTOMIZADO (Diferencial 7) ---
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "mensagem": "Erro de validação nos dados enviados",
            "detalhes": exc.errors()
        },
    )

# --- DATABASE MOCK ---
voluntarios_db: Dict[int, 'Voluntario'] = {}
next_id: int = 1 

# --- SCHEMAS COM EXEMPLOS (Diferencial 9) ---
class VoluntarioCreate(BaseModel):
    nome: str = Field(min_length=3, examples=["João Silva"])
    email: EmailStr = Field(examples=["joao@email.com"])
    telefone: str = Field(min_length=8, examples=["11999998888"])
    cargo_pretendido: str = Field(min_length=3, examples=["Desenvolvedor Python"])
    disponibilidade: Disponibilidade

class VoluntarioUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=3)
    email: Optional[EmailStr] = None 
    telefone: Optional[str] = Field(None, min_length=8)
    cargo_pretendido: Optional[str] = Field(None, min_length=3)
    disponibilidade: Optional[Disponibilidade] = None
    status: Optional[StatusVoluntario] = None

class Voluntario(VoluntarioCreate):
    id: int
    data_inscricao: datetime
    status: StatusVoluntario = StatusVoluntario.em_analise
    model_config = ConfigDict(from_attributes=True) 

class VoluntariosResponse(BaseModel):
    total_itens: int
    dados: List[Voluntario]

# --- ENDPOINTS ---

@app.post("/voluntarios", response_model=Voluntario, status_code=status.HTTP_201_CREATED)
def cadastrar_voluntario(voluntario_data: VoluntarioCreate):
    global next_id
    if any(v.email == voluntario_data.email for v in voluntarios_db.values()):
        raise HTTPException(status_code=409, detail="Email já cadastrado.")

    voluntario = Voluntario(
        id=next_id,
        data_inscricao=datetime.now(),
        **voluntario_data.model_dump()
    )
    voluntarios_db[next_id] = voluntario
    next_id += 1
    return voluntario

@app.get("/voluntarios", response_model=VoluntariosResponse)
def listar_voluntarios(
    status_filtro: Optional[StatusVoluntario] = None,
    cargo_filtro: Optional[str] = None,
    disponibilidade_filtro: Optional[Disponibilidade] = None,
    search_term: Optional[str] = None,
    skip: int = 0,
    limit: int = 10
):
    lista_filtrada = []
    search = search_term.lower() if search_term else None

    for vol in voluntarios_db.values():
        if vol.status == StatusVoluntario.inativo and status_filtro != StatusVoluntario.inativo:
            continue
            
        match_term = True
        if search:
            data = f"{vol.nome} {vol.email} {vol.cargo_pretendido}".lower()
            match_term = search in data
        
        match_status = status_filtro is None or vol.status == status_filtro
        match_cargo = cargo_filtro is None or cargo_filtro.lower() in vol.cargo_pretendido.lower()
        match_dispo = disponibilidade_filtro is None or vol.disponibilidade == disponibilidade_filtro
        
        if all([match_status, match_cargo, match_dispo, match_term]):
            lista_filtrada.append(vol)
            
    return VoluntariosResponse(
        total_itens=len(lista_filtrada),
        dados=lista_filtrada[skip : skip + limit]
    )

@app.get("/voluntarios/{id}", response_model=Voluntario)
def buscar_voluntario(id: int):
    vol = voluntarios_db.get(id)
    if not vol or vol.status == StatusVoluntario.inativo:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")
    return vol

@app.put("/voluntarios/{id}", response_model=Voluntario)
def atualizar_voluntario(id: int, update_data: VoluntarioUpdate):
    if id not in voluntarios_db or voluntarios_db[id].status == StatusVoluntario.inativo:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    
    if "email" in update_dict:
        if any(v.email == update_dict["email"] and v_id != id for v_id, v in voluntarios_db.items()):
            raise HTTPException(status_code=409, detail="Email já está em uso.")

    for key, value in update_dict.items():
        setattr(voluntarios_db[id], key, value)
    return voluntarios_db[id]

@app.delete("/voluntarios/{id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_voluntario(id: int):
    if id not in voluntarios_db or voluntarios_db[id].status == StatusVoluntario.inativo:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")
    
    voluntarios_db[id].status = StatusVoluntario.inativo
    return