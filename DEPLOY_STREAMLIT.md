# Publicação no Streamlit Community Cloud

## 1. Criar o repositório no GitHub

1. Acesse [github.com](https://github.com) e crie uma conta, se ainda não tiver uma.
2. Clique em **New repository**.
3. Use um nome como `indicador-pedidos-decor`.
4. Escolha **Public** para usar o plano gratuito do Streamlit Community Cloud.
5. Clique em **Create repository**.

## 2. Enviar os arquivos

1. Baixe e extraia o arquivo `pedidos_decor_python_streamlit.zip`.
2. No repositório recém-criado, clique em **Add file** e depois em **Upload files**.
3. Envie todos os arquivos e pastas extraídos, inclusive `.streamlit/config.toml`.
4. Não envie a planilha com dados: o próprio dashboard terá um botão para carregar o Excel.
5. Clique em **Commit changes**.

> A planilha não vai ao GitHub. Assim, você mantém os dados fora do repositório e atualiza o indicador apenas carregando um novo arquivo Excel no menu lateral.

## 3. Publicar no Streamlit

1. Acesse [share.streamlit.io](https://share.streamlit.io).
2. Entre com a sua conta do GitHub.
3. Clique em **Create app**.
4. Selecione o repositório `indicador-pedidos-decor`.
5. Em **Main file path**, informe `app.py`.
6. Clique em **Deploy**.

Em alguns minutos, o Streamlit mostrará um link público. Salve esse link para abrir o indicador em qualquer computador ou celular.

## Atualização dos dados

Abra o link do dashboard e use o menu lateral **Atualizar dados**. Selecione o novo arquivo `bancodedados(decor).xlsx`; o indicador recalculará os KPIs, gráficos e filtros automaticamente.
