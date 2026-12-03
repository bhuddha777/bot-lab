# Upload automático pro YouTube: configuração (uma vez só)

Uma chave de API (API key) só lê dados públicos. Pra **enviar** vídeo, o YouTube exige
OAuth: um "cliente OAuth" + a sua autorização, que gera um *refresh token*.

## 1. Google Cloud Console (console.cloud.google.com), no seu projeto
1. **APIs e serviços > Biblioteca**: ative **YouTube Data API v3**.
2. **Tela de permissão OAuth**: tipo *Externo*; adicione seu e-mail em *Usuários de teste*.
   Depois clique em **Publicar app** (status "Em produção"). Em "Teste", o token vence em 7 dias.
3. **Credenciais > Criar credenciais > ID do cliente OAuth**, tipo **Aplicativo da Web**,
   URI de redirecionamento autorizado: `https://developers.google.com/oauthplayground`
   Guarde o *ID do cliente* e a *chave secreta do cliente*.

## 2. Gerar o refresh token (no navegador, dá pelo celular)
1. Abra https://developers.google.com/oauthplayground
2. Engrenagem (canto superior direito) > marque **Use your own OAuth credentials** > cole ID e chave.
3. No campo "Input your own scopes", cole:
   `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl`
4. **Authorize APIs** > entre com a conta **do canal** > aceite o aviso "app não verificado"
   (o app é seu) > **Exchange authorization code for tokens** > copie o **Refresh token**.

## 3. Segredos no GitHub (nunca cole no chat nem no código)
github.com/bhuddha777/bot-lab > Settings > Secrets and variables > Actions > New repository secret:
- `YT_CLIENT_ID`
- `YT_CLIENT_SECRET`
- `YT_REFRESH_TOKEN`

## 4. Enviar um vídeo
Cada vídeo pronto ganha um branch `envio-NN` com vídeo, legenda, miniatura e textos.
github.com/bhuddha777/bot-lab > **Actions > publicar no YouTube > Run workflow** > número do vídeo.
Opcional: data em "agendar" (ex.: `2026-12-05T18:00:00-03:00`).

O vídeo **sempre sobe privado**. Você confere no Studio e publica (ou deixa agendado).
Depois do envio, pode apagar o branch `envio-NN`.

## Limites do YouTube
- Projetos de API não auditados: o YouTube trava os vídeos enviados como **privados**.
  Você muda pra público no Studio (um clique). Pra tirar a trava: formulário de auditoria
  da YouTube API ("YouTube API Services - Audit and Quota Extension Form").
- Miniatura personalizada exige o canal verificado por telefone (youtube.com/verify).
- Cota grátis: 10.000 unidades/dia; um envio completo (vídeo + miniatura + legenda) usa ~2.050. Dá 4 vídeos por dia.
