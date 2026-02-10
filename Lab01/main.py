import streamlit as st
from azure.storage.blob import BlobServiceClient
import os
import pymssql
import pyodbc
import uuid
import json
from dotenv import load_dotenv

SQL_SERVER = "dbsrvdevwestuslab001.database.windows.net"
SQL_DATABASE = "sqllab001dbdevwestus"
SQL_USER = "slelissantosadminuser6202@dbsrvdevwestuslab001"
SQL_PASSWORD = "73*59639Jqes7c*mF298WT9BG"

blobConnectionString = "DefaultEndpointsProtocol=https;AccountName=stadevlab001westus001;AccountKey=KH7o6+kvjldWhOAD5lmBOtQ2m4EBKymjC/eXplJBULP3rINj6mhy2H8G/75ZvkQEVUehUacg2TQQ+AStCE46IQ==;EndpointSuffix=core.windows.net"
blobContainerName = "fotos"
blobAccountName = "stadevlab001westus001"

st.title('Cadastro de Produtos')

#Form Cadastro prod
product_name = st.text_input('Nome do Produto')
product_price = st.number_input('Preço do Produto', min_value=0.0, format='%.2f')
product_description = st.text_area('Descrição do Produto')
product_image = st.file_uploader('Imagem do Produto', type=['jpeg', 'png', 'jpg'])

#Save Img Blob
def upload_blob(file):
    blob_service_client = BlobServiceClient.from_connection_string(blobConnectionString)
    container_client = blob_service_client.get_container_client(blobContainerName)
    blob_name = str(uuid.uuid4()) + file.name
    blob_client = container_client.get_blob_client(blob_name)
    blob_client.upload_blob(file.read(), overwrite=True)
    image_url = f"https://{blobAccountName}.blob.core.windows.net/{blobContainerName}/{blob_name}"
    return image_url

def insert_product(product_name, product_price, product_description, product_image):
    try:
        image_url = upload_blob(product_image)
        conn = pymssql.connect(server=SQL_SERVER, user=SQL_USER, password=SQL_PASSWORD, database=SQL_DATABASE)
        cursor = conn.cursor()
        insert_sql = f"INSERT INTO Produtos (nome, preco, descricao, imagem_url) VALUES ('{product_name}', '{product_price}', '{product_description}', '{image_url}')"
        print(insert_sql)
        cursor.execute(insert_sql)
        '''cursor.execute(f"INSERT INTO dbo.Produtos (nome, preco, descricao, imagem_url) VALUES ('{product_name}', '{product_price}', '{product_description}', '{image_url}')")'''
        conn.commit()
        conn.close()
        return True
    
    except Exception as e:
        st.error(f'Erro ao Inserir Produto: {e}')
        return False

def list_products():
    try:
        conn = pymssql.connect(server=SQL_SERVER, user=SQL_USER, password=SQL_PASSWORD, database=SQL_DATABASE)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Produtos")
        rows = cursor.fetchall()
        conn.close()
        return rows
    except Exception as e:
        st.error(f'Erro ao listar Produtos: {e}')
        return []

def list_produtos_screen():
    products = list_products()
    print(products)
    cards_por_linha = 3
    cols = st.columns(cards_por_linha)
    for i, product in enumerate(products):
        col = cols[i % cards_por_linha]
        with col:
            st.markdown(f"### {product[1]}")
            st.write(f"**Descrição:** {product[2]}")
            st.write(f"**Preço:** R$ {product[3]:.2f}")
            
            if product [4]:
                html_img = f'<img src="{product[4]}" width="200" height="200" alt="Imagem Produto">'   
                st.markdown(html_img, unsafe_allow_html=True)

            st.markdown("---")
            
            if (i + 1) % cards_por_linha == 0 and (i + 1) < len(products):
                cols = st.columns(cards_por_linha)
            else:
                '''st.info("Nenhum produto encontrado.")'''

if st.button('Salvar Produto'):
    insert_product(product_name, product_price, product_description, product_image)
    return_message = 'Produto Salvo com sucesso'

st.header('Produtos Cadastrados')

if st.button('Listar Produtos'):
    list_produtos_screen()
    return_message = 'Produtos Listados com sucesso'