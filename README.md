# Milhascar: site + Instagram automático

- **Site**: `site/` (HTML puro, publicado de graça no GitHub Pages)
- **Posts**: `site/posts/img/` (imagens) e `site/posts/fila.json` (legendas)
- **Robô**: `.github/workflows/post-diario.yml` publica 1 post por dia às 11:30 (Brasília)

Nada aqui usa IA ou serviço pago. Tudo roda no GitHub, de graça.

---

## Passo a passo (só precisa fazer uma vez)

### 1. Deixar o repositório público e ligar o site
1. No GitHub, abra o repositório **milhascar** → **Settings** → **General** → lá embaixo, **Change visibility** → **Public**.
   (O plano gratuito só publica site de repositório público. Não tem nenhuma senha aqui dentro: o token fica guardado como segredo.)
2. **Settings** → **Pages** → em *Source*, escolha **GitHub Actions**.
3. Aba **Actions** → **Publicar site** → **Run workflow**.
   Em 1 minuto o site fica no ar em `https://victorarcoslab.github.io/milhascar/`.

### 2. Instagram como conta profissional
No app do Instagram da @milhascar: **Configurações** → **Tipo de conta e ferramentas** → **Mudar para conta profissional** → **Empresa**.

### 3. Criar o app na Meta e pegar o token
1. Entre em <https://developers.facebook.com/> com o seu Facebook e clique em **Meus apps** → **Criar app**.
2. Caso de uso: **Gerenciar mensagens e conteúdo no Instagram** (ou "Outro" → tipo **Empresa**). Dê o nome `Milhascar Robo`.
3. No painel do app, vá em **Instagram** → **Configuração da API com login do Instagram**.
4. Em **Gerar tokens de acesso**, clique em **Adicionar conta** e entre com a @milhascar. Autorize tudo.
5. Clique em **Gerar token** ao lado da conta e copie o token (começa com `IGAA...`).
   Não mande esse token para ninguém, nem no chat.

> O app pode ficar em modo *Desenvolvimento*: para postar na sua própria conta não precisa de revisão da Meta.

### 4. Guardar o token no GitHub
Repositório → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**
- Nome: `IG_TOKEN`
- Valor: o token copiado

### 5. Renovação automática do token (para nunca expirar)
O token do Instagram vale 60 dias. Um robô renova toda segunda-feira, mas para isso precisa de uma chave do GitHub:
1. <https://github.com/settings/personal-access-tokens/new>
2. Nome `milhascar-robo`, validade **No expiration** (ou a maior possível), *Repository access* → **Only select repositories** → `milhascar`.
3. Em *Permissions* → **Secrets** → **Read and write**. Gere e copie.
4. Crie outro segredo no repositório: nome `GH_PAT`, valor = essa chave.

### 6. Testar
Aba **Actions** → **Post diário no Instagram** → **Run workflow** → em *Número do post* digite `1` → **Run**.
Se ficar verde, o post 1 apareceu no Instagram. A partir daí, ele posta sozinho todo dia.

---

## Como mudar coisas

| Quero… | Onde |
|---|---|
| Colocar WhatsApp, horário, cidade | `site/config.js` |
| Mudar o horário da postagem | `.github/workflows/post-diario.yml` (linha `cron`, em horário UTC = Brasília + 3h) |
| Mudar a data de início da fila | `robo.json` |
| Pausar as postagens | Actions → Post diário → **⋯** → *Disable workflow* |
| Criar mais posts | adicione em `scripts/conteudo.py` e rode `python scripts/gerar_posts.py` |

A fila tem 60 posts. Quando acaba, recomeça do primeiro.
