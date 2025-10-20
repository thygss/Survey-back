# Sistema de Face Matching - Backend

Este backend fornece funcionalidades para upload de fotos e comparação de faces (face matching) usando FastAPI.

## Funcionalidades

- ✅ Upload de fotos com validação
- ✅ Detecção automática de faces
- ✅ Comparação de faces entre duas fotos
- ✅ Armazenamento seguro de arquivos
- ✅ API RESTful completa
- ✅ Autenticação de usuários
- ✅ Documentação automática (Swagger)

## Instalação

1. **Clone o repositório e instale as dependências:**

```bash
pip install -r requirements.txt
```

2. **Configure o banco de dados (PostgreSQL recomendado)**

3. **Execute a configuração inicial:**

```python
python setup.py
```

4. **Inicie o servidor:**

```bash
uvicorn main:app --reload
```

## Endpoints Principais

### Autenticação

- `POST /signup` - Cadastro de usuário
- `POST /login` - Login e obtenção de token

### Fotos e Face Matching

- `POST /photos/upload` - Upload de foto
- `GET /photos/` - Listar fotos do usuário
- `GET /photos/{photo_id}` - Visualizar foto
- `DELETE /photos/{photo_id}` - Remover foto
- `POST /photos/compare` - Comparar duas fotos
- `GET /photos/{photo_id}/faces` - Listar faces detectadas
- `GET /photos/{photo_id}/matches` - Histórico de comparações

## Exemplos de Uso

### 1. Upload de Foto

```python
import requests

# Fazer login primeiro
login_response = requests.post("http://localhost:8000/login", json={
    "email": "user@example.com",
    "password": "password"
})
token = login_response.json()["access_token"]

# Upload da foto
headers = {"Authorization": f"Bearer {token}"}
files = {"file": open("foto.jpg", "rb")}

response = requests.post(
    "http://localhost:8000/photos/upload",
    files=files,
    headers=headers
)

print(response.json())
# Retorna: {
#   "id": 1,
#   "filename": "uuid-generated-name.jpg",
#   "face_detected": true,
#   "face_count": 1,
#   ...
# }
```

### 2. Comparar Faces

```python
# Comparar duas fotos
compare_data = {
    "photo1_id": 1,
    "photo2_id": 2,
    "threshold": 0.6  # opcional, padrão é 0.6
}

response = requests.post(
    "http://localhost:8000/photos/compare",
    json=compare_data,
    headers=headers
)

print(response.json())
# Retorna: {
#   "photo1_id": 1,
#   "photo2_id": 2,
#   "similarity_score": 0.85,
#   "is_match": true,
#   "confidence": "alta"
# }
```

### 3. Usando JavaScript (Frontend)

```javascript
// Upload de foto
async function uploadPhoto(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch("/photos/upload", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: formData,
  });

  return await response.json();
}

// Comparar faces
async function compareFaces(photo1Id, photo2Id) {
  const response = await fetch("/photos/compare", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({
      photo1_id: photo1Id,
      photo2_id: photo2Id,
      threshold: 0.6,
    }),
  });

  return await response.json();
}
```

## Estrutura do Banco de Dados

### Tabela `photos`

- `id` - ID único da foto
- `filename` - Nome único do arquivo
- `original_filename` - Nome original do arquivo
- `file_path` - Caminho físico do arquivo
- `file_size` - Tamanho em bytes
- `content_type` - Tipo MIME
- `uploaded_at` - Data/hora do upload
- `user_id` - ID do usuário proprietário

### Tabela `face_encodings`

- `id` - ID único do encoding
- `photo_id` - Referência à foto
- `encoding_data` - Dados do encoding (JSON)
- `confidence` - Nível de confiança
- `face_location` - Coordenadas da face (JSON)

### Tabela `face_matches`

- `id` - ID único da comparação
- `photo1_id` - Primeira foto comparada
- `photo2_id` - Segunda foto comparada
- `similarity_score` - Score de similaridade (0-1)
- `is_match` - Se é um match (boolean)
- `threshold_used` - Threshold usado na comparação
- `matched_at` - Data/hora da comparação

## Configurações

### Validação de Arquivos

- **Tipos permitidos:** JPG, PNG, GIF, BMP, WebP
- **Tamanho máximo:** 10MB
- **Validação:** Tipo MIME e estrutura da imagem

### Face Recognition

- **Biblioteca:** face_recognition (baseada em dlib)
- **Threshold padrão:** 0.6 (ajustável por requisição)
- **Preprocessing:** Melhoria automática de contraste

### Segurança

- **Autenticação:** JWT tokens
- **Arquivos:** Nomes únicos (UUID)
- **Acesso:** Usuários só veem suas próprias fotos

## Documentação da API

Após iniciar o servidor, acesse:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## Exemplos para Frontend

### HTML + JavaScript Básico

```html
<!DOCTYPE html>
<html>
  <head>
    <title>Face Matching</title>
  </head>
  <body>
    <h1>Upload e Comparação de Faces</h1>

    <!-- Upload de fotos -->
    <div>
      <h2>Upload Foto 1</h2>
      <input type="file" id="photo1" accept="image/*" />
      <button onclick="uploadPhoto('photo1', 1)">Upload</button>
    </div>

    <div>
      <h2>Upload Foto 2</h2>
      <input type="file" id="photo2" accept="image/*" />
      <button onclick="uploadPhoto('photo2', 2)">Upload</button>
    </div>

    <!-- Comparação -->
    <div>
      <h2>Comparar Faces</h2>
      <input type="number" id="id1" placeholder="ID Foto 1" />
      <input type="number" id="id2" placeholder="ID Foto 2" />
      <button onclick="compareFaces()">Comparar</button>
    </div>

    <div id="result"></div>

    <script>
      const token = "SEU_TOKEN_AQUI"; // Obter do login

      async function uploadPhoto(inputId, photoNumber) {
        const fileInput = document.getElementById(inputId);
        const file = fileInput.files[0];

        if (!file) {
          alert("Selecione um arquivo");
          return;
        }

        const formData = new FormData();
        formData.append("file", file);

        try {
          const response = await fetch("/photos/upload", {
            method: "POST",
            headers: {
              Authorization: `Bearer ${token}`,
            },
            body: formData,
          });

          const result = await response.json();
          alert(`Foto ${photoNumber} uploaded! ID: ${result.id}`);
          console.log(result);
        } catch (error) {
          alert("Erro no upload: " + error.message);
        }
      }

      async function compareFaces() {
        const id1 = document.getElementById("id1").value;
        const id2 = document.getElementById("id2").value;

        if (!id1 || !id2) {
          alert("Digite os IDs das duas fotos");
          return;
        }

        try {
          const response = await fetch("/photos/compare", {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
            body: JSON.stringify({
              photo1_id: parseInt(id1),
              photo2_id: parseInt(id2),
            }),
          });

          const result = await response.json();
          document.getElementById("result").innerHTML = `
                    <h3>Resultado da Comparação:</h3>
                    <p><strong>Score de Similaridade:</strong> ${(
                      result.similarity_score * 100
                    ).toFixed(1)}%</p>
                    <p><strong>É um Match:</strong> ${
                      result.is_match ? "SIM" : "NÃO"
                    }</p>
                    <p><strong>Confiança:</strong> ${result.confidence}</p>
                `;
        } catch (error) {
          alert("Erro na comparação: " + error.message);
        }
      }
    </script>
  </body>
</html>
```

## Troubleshooting

### Problemas Comuns

1. **Erro de instalação do dlib/face_recognition:**

   ```bash
   # No Windows, instale o Visual Studio Build Tools primeiro
   # Ou use conda:
   conda install -c conda-forge dlib
   pip install face_recognition
   ```

2. **Erro "No face found":**

   - Verifique se a imagem contém faces visíveis
   - Tente imagens com maior resolução
   - Verifique se a face não está muito escura/clara

3. **Performance lenta:**

   - Use imagens menores (redimensione antes do upload)
   - Considere usar GPU para processamento (dlib com CUDA)

4. **Erro de permissão de arquivos:**
   - Verifique permissões da pasta `uploads/`
   - Execute com privilégios adequados

## Próximos Passos

Para o frontend, você pode:

1. **React/Vue/Angular:** Criar componentes para upload e comparação
2. **Mobile:** Usar com React Native ou Flutter
3. **Desktop:** Integrar com Electron

O backend está pronto para qualquer tipo de frontend que você queira desenvolver!
