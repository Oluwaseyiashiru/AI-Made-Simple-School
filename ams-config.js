/* AI Made Simple School: site-wide settings. Edit here, then publish.
   apiUrl  = the "Web app" URL of your Google Apps Script (see google-apps-script-ams.js, step 6).
             Leave it empty until the script is deployed. Until then the Stay-ahead form opens WhatsApp so no lead is lost
   courseUrl = checks access codes and sends each learner their lessons (Supabase, section "aimss").
   payUrl = checks a Sprint payment with Paystack and gives the buyer their code.
   mailFrom = the address weekly emails are sent from. */
window.AMS_API = {
  courseUrl: 'https://vpbozjamhxlwrdgnjdsl.supabase.co/functions/v1/aimss',
  payUrl: 'https://vpbozjamhxlwrdgnjdsl.supabase.co/functions/v1/aimss-pay',
  apiUrl: '',
  mailFrom: 'updates@aimadesimpleschool.com',
  whatsapp: '2347033134979'
};
