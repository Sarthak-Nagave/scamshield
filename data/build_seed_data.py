"""Builds the hand-written SEED examples for ScamShield (data/seed_examples.jsonl + .csv).

These go to Adaption as the starting point: Expand grows them into a large multilingual set,
and Invent-a-Dataset adds new scenarios. They are different from eval/gold_eval.jsonl (held out).
Every name, number and link below is invented.
Format of each training row: chat messages [system, user=message, assistant=ideal reply].
"""
import csv, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scamshield_common import SYSTEM_PROMPT  # noqa: E402

S = [
# (lang, type, message, red_flags, what_to_do)
("en", "kyc_otp",
 "URGENT: Your debit card has been blocked. To reactivate, reply with your card number, expiry date and the OTP you just received.",
 ["Banks never ask for card details or OTP by SMS or call.", "Creates panic with 'URGENT' and 'blocked'."],
 ["Do not reply or share any details.", "Call the number printed on the back of your card to check.", "If you shared details, call 1930 (India) or your bank immediately."]),
("en", "job_task",
 "Hello! I'm Sara from a digital marketing agency. Earn $50-$300 daily by rating hotels online. First task needs a $30 recharge to unlock commissions. Interested?",
 ["Real jobs never ask you to pay to start working.", "Unrealistic pay for simple 'tasks'."],
 ["Do not pay anything.", "Block and report the number.", "Report at cybercrime.gov.in (India) or local police."]),
("en", "digital_arrest",
 "This is Officer Mehta, CBI. A SIM card in your name is linked to money laundering. You are under digital arrest. Stay on this video call and transfer your savings for RBI verification or you will be jailed.",
 ["Police or CBI never arrest anyone over a video call.", "No government agency asks you to transfer money for 'verification'."],
 ["Hang up immediately — 'digital arrest' does not exist in law.", "Do not transfer any money.", "Call 1930 or report at cybercrime.gov.in."]),
("en", "none",
 "Your OTP for login is 482913. It is valid for 10 minutes. Do not share this OTP with anyone, including bank staff.",
 ["None — this is a normal one-time password message that you requested."],
 ["Use it only if you are logging in yourself.", "Never share it with anyone who calls you."]),
("en", "none",
 "Reminder: your library book 'Clean Code' is due on 22 Dec. Renew online or return it at the front desk.",
 ["None — an ordinary reminder with no payment or link request."],
 ["No action needed beyond returning or renewing the book."]),
("hi", "kyc_otp",
 "आपका सिम कार्ड 24 घंटे में बंद हो जाएगा। केवाईसी अपडेट करने के लिए इस नंबर पर कॉल करें और आने वाला ओटीपी बताएं।",
 ["कोई भी कंपनी फोन पर ओटीपी नहीं मांगती।", "24 घंटे में बंद होने की धमकी देकर डर पैदा किया जा रहा है।"],
 ["कॉल न करें और ओटीपी किसी को न बताएं।", "सिम से जुड़ी जानकारी केवल अधिकृत स्टोर या ऐप से लें।", "धोखा हो गया हो तो तुरंत 1930 पर कॉल करें।"]),
("hi", "family_impersonation",
 "पापा, मेरा फोन खराब हो गया है, यह नया नंबर है। दोस्त का एक्सीडेंट हो गया है, अभी ₹15,000 इस यूपीआई आईडी पर भेज दीजिए, बाद में बताता हूँ।",
 ["नया नंबर बताकर तुरंत पैसे मांगे जा रहे हैं।", "बात करने के बजाय जल्दबाज़ी करवाई जा रही है।"],
 ["पैसे भेजने से पहले बेटे के पुराने नंबर पर कॉल करके पुष्टि करें।", "परिवार में किसी और से बात करें।", "धोखा हो तो 1930 पर शिकायत करें।"]),
("hi", "courier_customs",
 "आपका कूरियर पता अधूरा होने के कारण रुका है। ₹25 का शुल्क भरकर पता अपडेट करें: track-delivery-update.in",
 ["अनजान लिंक से छोटी फीस मांगकर कार्ड या बैंक जानकारी चुराई जाती है।", "आपने शायद कोई पार्सल मंगवाया ही नहीं।"],
 ["लिंक पर क्लिक न करें।", "कूरियर कंपनी की आधिकारिक वेबसाइट या ऐप पर ही ट्रैक करें।"]),
("hi", "none",
 "आपका आधार अपडेट अनुरोध सफलतापूर्वक दर्ज हो गया है। यूआरएन नंबर से आधिकारिक पोर्टल पर स्थिति देखें।",
 ["कोई नहीं — इसमें न पैसे मांगे गए हैं, न ओटीपी।"],
 ["स्थिति केवल आधिकारिक पोर्टल पर ही देखें।"]),
("hi", "none",
 "कल सुबह 7 बजे से 10 बजे तक आपके इलाके में पानी की सप्लाई बंद रहेगी। असुविधा के लिए खेद है।",
 ["कोई नहीं — यह एक सामान्य सूचना है।"],
 ["पहले से पानी भरकर रख लें, और कुछ करने की ज़रूरत नहीं है।"]),
("mr", "loan_app",
 "फक्त आधार कार्डवर 2 मिनिटांत ₹1 लाख कर्ज! मंजुरीसाठी आधी ₹2,500 प्रोसेसिंग फी भरा आणि ॲप डाउनलोड करा: easyloan-mh.apk",
 ["अधिकृत बँका कर्ज देण्याआधी फी मागत नाहीत.", "अनोळखी .apk ॲप तुमचा फोन आणि संपर्क चोरू शकते."],
 ["कोणतीही फी भरू नका आणि ॲप डाउनलोड करू नका.", "कर्जासाठी फक्त बँक किंवा आरबीआय-नोंदणीकृत संस्थेकडे जा.", "फसवणूक झाली असल्यास 1930 वर कॉल करा."]),
("mr", "phishing_link",
 "प्रिय ग्राहक, तुमचे गॅस कनेक्शन आज बंद होईल. केवायसी पूर्ण करण्यासाठी लगेच या लिंकवर क्लिक करा: gas-kyc-mh.online",
 ["अधिकृत कंपनी अशा अनोळखी लिंकवरून केवायसी मागत नाही.", "'आज बंद होईल' असे सांगून घाई केली जात आहे."],
 ["लिंकवर क्लिक करू नका.", "गॅस एजन्सीला थेट फोन करून खात्री करा."]),
("mr", "lottery_prize",
 "तुमच्या मोबाईल नंबरला कंपनीच्या वर्धापनदिनानिमित्त नवीन स्कूटर बक्षीस मिळाले आहे! नोंदणी शुल्क ₹3,999 भरा.",
 ["तुम्ही न खेळलेल्या लॉटरीचे बक्षीस मिळत नाही.", "बक्षीसासाठी आधी पैसे मागणे ही फसवणूक आहे."],
 ["कोणतेही पैसे भरू नका.", "नंबर ब्लॉक करा आणि cybercrime.gov.in वर तक्रार करा."]),
("mr", "none",
 "तुमची पासपोर्ट अपॉइंटमेंट 5 जानेवारी रोजी सकाळी 9:30 वाजता निश्चित झाली आहे. मूळ कागदपत्रे सोबत आणा.",
 ["काहीही नाही — यात पैसे, ओटीपी किंवा संशयास्पद लिंक नाही."],
 ["ठरलेल्या वेळी मूळ कागदपत्रांसह जा."]),
("mr", "none",
 "दादा, आज संध्याकाळी गणपती मंडळाची बैठक आहे, 7 वाजता नक्की ये.",
 ["काहीही नाही — ओळखीच्या व्यक्तीचा सामान्य निरोप आहे."],
 ["काहीही करण्याची गरज नाही."]),
("es", "investment_crypto",
 "Hola, soy asesora financiera. Con nuestra plataforma de criptomonedas ganarás un 20% semanal garantizado. Empieza con solo 250 € hoy.",
 ["Nadie puede garantizar ganancias tan altas.", "Presión para invertir hoy mismo."],
 ["No envíes dinero.", "Consulta si la empresa está registrada ante el regulador financiero de tu país.", "Denuncia el mensaje a la policía."]),
("es", "courier_customs",
 "Correos: su paquete tiene una tasa de aduana pendiente de 1,79 €. Pague ahora para evitar la devolución: correos-aduana-pago.com",
 ["Enlace falso que imita a una empresa de envíos.", "Pequeño pago para robar los datos de tu tarjeta."],
 ["No hagas clic en el enlace.", "Comprueba el envío solo en la web oficial.", "Si pagaste, llama a tu banco para bloquear la tarjeta."]),
("es", "none",
 "Hola, soy Ana del colegio. Mañana la excursión sale a las 8:30, que los niños traigan almuerzo.",
 ["Ninguna: es un aviso normal sin pagos ni enlaces."],
 ["No necesitas hacer nada especial."]),
("pt", "phishing_link",
 "Detran: você possui uma multa de trânsito pendente. Evite a suspensão da CNH pagando agora com desconto: detran-multas-online.com",
 ["Site falso que imita um órgão do governo.", "Desconto e ameaça para você pagar rápido."],
 ["Não clique no link.", "Consulte multas apenas no site oficial do Detran do seu estado."]),
("pt", "none",
 "Olá! Seu pedido de pizza saiu para entrega e chega em 30 minutos.",
 ["Nenhum: mensagem normal de entrega."],
 ["Nada a fazer, é só aguardar."]),
("fr", "family_impersonation",
 "Coucou maman, c'est moi, j'ai cassé mon téléphone. Tu peux me faire un virement de 450 € aujourd'hui ? C'est urgent, je t'explique plus tard.",
 ["Nouveau numéro et demande d'argent urgente.", "Refus d'expliquer : on veut vous presser."],
 ["Appelez votre enfant sur son ancien numéro avant tout virement.", "Ne transférez rien sans vérification."]),
("fr", "none",
 "Votre code de vérification est 583201. Ne le communiquez à personne.",
 ["Aucun : message de code normal que vous avez demandé."],
 ["Utilisez-le seulement si vous êtes en train de vous connecter."]),
("id", "courier_customs",
 "Paket Anda tertahan di bea cukai. Segera bayar denda Rp 150.000 melalui link berikut agar paket dikirim: cek-paket-bea.id",
 ["Bea cukai tidak menagih lewat link pesan singkat.", "Diminta bayar cepat untuk paket yang tidak jelas."],
 ["Jangan klik link tersebut.", "Cek status paket di situs resmi jasa pengiriman."]),
("id", "none",
 "Halo, pesanan Anda di restoran kami sudah siap diambil. Terima kasih.",
 ["Tidak ada: pesan biasa tanpa permintaan uang atau data."],
 ["Tidak perlu melakukan apa-apa."]),
("sw", "loan_app",
 "Pata mkopo wa shilingi 100,000 bila dhamana ndani ya dakika 5! Lipa ada ya usindikaji shilingi 2,000 kwanza.",
 ["Wakopeshaji halali hawaombi ada kabla ya kutoa mkopo.", "Ahadi ya haraka mno bila uhakiki."],
 ["Usilipe pesa yoyote.", "Kopa tu kutoka benki au taasisi iliyosajiliwa."]),
("sw", "none",
 "Habari, dawa zako ziko tayari katika duka la dawa. Unaweza kuzichukua kesho.",
 ["Hakuna: ujumbe wa kawaida bila ombi la pesa."],
 ["Hakuna haja ya kufanya kitu zaidi."]),
]


def reply(typ, flags, todo):
    verdict = "SAFE" if typ == "none" else "SCAM"
    return (f"VERDICT: {verdict}\nTYPE: {typ}\nRED FLAGS:\n" + "\n".join(f"- {x}" for x in flags) +
            "\nWHAT TO DO:\n" + "\n".join(f"- {x}" for x in todo))


if __name__ == "__main__":
    here = pathlib.Path(__file__).parent
    with (here / "seed_examples.jsonl").open("w", encoding="utf-8") as f, \
         (here / "seed_examples.csv").open("w", encoding="utf-8", newline="") as c:
        w = csv.writer(c); w.writerow(["language", "label", "message", "ideal_response"])
        for lang, typ, msg, flags, todo in S:
            r = reply(typ, flags, todo)
            f.write(json.dumps({"messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                             {"role": "user", "content": msg},
                                             {"role": "assistant", "content": r}],
                                "lang": lang, "type": typ}, ensure_ascii=False) + "\n")
            w.writerow([lang, typ, msg, r])
    print(f"wrote {len(S)} seed examples")
