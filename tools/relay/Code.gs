/**
 * Intermediário do formulário de contato do portfólio.
 * Recebe a mensagem do site, envia para o WhatsApp da Isabella (CallMeBot)
 * e manda uma cópia por e-mail. As chaves ficam em Propriedades do script,
 * nunca no site público.
 *
 * Propriedades do script (Configurações do projeto > Propriedades do script):
 *   WA_PHONE   número com DDI, ex.: 5512991386327
 *   WA_APIKEY  chave que o CallMeBot enviou no WhatsApp
 *   EMAIL      e-mail para a cópia (opcional)
 */

var LIMITE_POR_HORA = 15;

function doPost(e) {
  try {
    var d = JSON.parse((e && e.postData && e.postData.contents) || '{}');

    // armadilha para robôs: campo invisível preenchido ou envio rápido demais
    if (d.site || (d.t && d.t < 3000)) return resp({ ok: true });

    var nome = limpa(d.nome, 80);
    var contato = limpa(d.contato, 120);
    if (!nome || !contato) return resp({ ok: false, erro: 'campos' });

    var cache = CacheService.getScriptCache();
    var n = Number(cache.get('envios') || 0);
    if (n >= LIMITE_POR_HORA) return resp({ ok: false, erro: 'limite' });
    cache.put('envios', String(n + 1), 3600);

    var empresa = limpa(d.empresa, 120);
    var servicos = limpa(d.servicos, 300);
    var msg = limpa(d.msg, 1500);

    var texto = '*Nova mensagem do portfólio*\n\n' +
      '*Nome:* ' + nome + '\n' +
      (empresa ? '*Empresa:* ' + empresa + '\n' : '') +
      '*Responder em:* ' + contato + '\n' +
      (servicos ? '*Interesse:* ' + servicos + '\n' : '') +
      (msg ? '\n' + msg : '');

    var p = PropertiesService.getScriptProperties();
    var okWa = false;
    if (p.getProperty('WA_PHONE') && p.getProperty('WA_APIKEY')) {
      var url = 'https://api.callmebot.com/whatsapp.php?phone=' + encodeURIComponent(p.getProperty('WA_PHONE')) +
        '&apikey=' + encodeURIComponent(p.getProperty('WA_APIKEY')) +
        '&text=' + encodeURIComponent(texto);
      var r = UrlFetchApp.fetch(url, { muteHttpExceptions: true });
      okWa = r.getResponseCode() === 200;
    }

    var okMail = false;
    if (p.getProperty('EMAIL')) {
      MailApp.sendEmail({
        to: p.getProperty('EMAIL'),
        subject: 'Portfólio: mensagem de ' + nome,
        body: texto.replace(/\*/g, ''),
        replyTo: contato.indexOf('@') > 0 ? contato : undefined
      });
      okMail = true;
    }

    return resp({ ok: okWa || okMail, whatsapp: okWa, email: okMail });
  } catch (err) {
    return resp({ ok: false, erro: 'interno' });
  }
}

// abrir a URL no navegador mostra se está no ar
function doGet() {
  return resp({ ok: true, status: 'no ar' });
}

// rode esta função uma vez no editor para autorizar e testar
function teste() {
  var r = doPost({ postData: { contents: JSON.stringify({
    nome: 'Teste', contato: 'teste@exemplo.com', msg: 'Mensagem de teste do portfólio.', t: 9999
  }) } });
  Logger.log(r.getContent());
}

function limpa(v, max) {
  return String(v || '').replace(/[\u0000-\u0008\u000B-\u001F]/g, '').trim().slice(0, max);
}

function resp(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
