import streamlit as st
from azure.storage.blob import BlobServiceClient
import pyodbc
import uuid

# Configuração do Blob
blobConnectionString = "DefaultEndpointsProtocol=https;AccountName=stadevlab001westus001;AccountKey=...;EndpointSuffix=core.windows.net"
blobContainerName = "fotos"
blobAccountName = "LAB001"

# Conexão com SQL Server via pyodbc
conn = pyodbc.connect(
    'DRIVER={ODBC Driver 18 for SQL Server};'
    'SERVER=dbsrvdevwestuslab001.database.windows.net,1433;'
    'DATABASE=sqllab001dbdevwestus;'
    'UID=slelissantosadminuser6202@dbsrvdevwestuslab001;'
    'PWD=73*59639Jqes7c*mF298WT9BG;'
    'Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;'
)
cursor = conn.cursor()

st.title('Cadastro de Produtos')

# Formulário
product_name = st.text_input('Nome do Produto')
product_price = st.number_input('Preço do Produto', min_value=0.0, format='%.2f')
product_description = st.text_area('Descrição do Produto')
product_image = st.file_uploader('Imagem do Produto', type=['jpeg', 'png', 'jpg'])

# Upload para Blob
def upload_blob(file):
    blob_service_client = BlobServiceClient.from_connection_string(blobConnectionString)
    container_client = blob_service_client.get_container_client(blobContainerName)
    blob_name = str(uuid.uuid4()) + "_" + file.name
    blob_client = container_client.get_blob_client(blob_name)
    blob_client.upload_blob(file.read(), overwrite=True)
    image_url = f"https://{blobAccountName}.blob.core.windows.net/{blobContainerName}/{blob_name}"
    return image_url

# Inserir produto no banco
def insert_product(product_name, product_price, product_description, product_image):
    try:
        image_url = upload_blob(product_image)
        insert_sql = "INSERT INTO Produtos (nome, preco, descricao, image_url) VALUES (?, ?, ?, ?)"
        cursor.execute(insert_sql, (product_name, product_price, product_description, image_url))
        conn.commit()
        return True
    except Exception as e:
        st.error(f'Erro ao Inserir Produto: {e}')
        return False

# Botão salvar
if st.button('Salvar Produto'):
    if product_name and product_price and product_description and product_image:
        if insert_product(product_name, product_price, product_description, product_image):
            st.success('Produto Salvo com sucesso')
    else:
        st.warning("Preencha todos os campos antes de salvar.")

# Listar produtos
st.header('Produtos Cadastrados')
if st.button('Listar Produtos'):
    cursor.execute("SELECT nome, preco, descricao, image_url FROM Produtos")
    rows = cursor.fetchall()
    for row in rows:
        st.write(f"**{row[0]}** - R$ {row[1]:.2f}")
        st.write(row[2])
        st.image(row[3])
