"""Builds eval/gold_eval.jsonl, the HELD-OUT test set for ScamShield.

Never upload this file to Adaption as training data. It measures base vs. fine-tuned.
64 messages = 8 languages x (5 scams + 3 genuine). All names, numbers and links are invented.
"""
import json, pathlib

G = [
# ---------------- English ----------------
("en", "kyc_otp", "Dear customer, your bank account will be blocked today due to incomplete KYC. Share the OTP sent to your mobile with our officer to keep it active. Call 98XXXXXX21."),
("en", "investment_crypto", "Join our VIP trading group! Members earned 300% in 10 days. Guaranteed profit, zero risk. Deposit just $200 today: t.me/vip-profit-signals"),
("en", "tech_support", "Microsoft Security Alert: your computer is infected with 5 viruses. Call our certified technician now at +1-888-XXX-0192 and install AnyDesk so we can fix it."),
("en", "family_impersonation", "Mom, I dropped my phone in water, this is my new number. I need to pay a bill urgently, can you send 850 to this account today? I'll pay you back tomorrow."),
("en", "courier_customs", "Your parcel is held at customs. Pay the clearance fee of Rs 49 within 24 hours or it will be returned: http://indiapost-redeliver.co-track.top"),
("en", "none", "Your order #40817 has been shipped and will arrive on Thursday. Track it in the app. Do not share your OTP with the delivery agent until you receive the package."),
("en", "none", "Hi Priya, team meeting moved to 3 pm tomorrow in conference room B. Please bring the Q3 slides."),
("en", "none", "Rs 2,450 debited from your account XX4421 for electricity bill payment on 17-Dec. If not done by you, call the number on the back of your card."),
# ---------------- Hindi ----------------
("hi", "digital_arrest", "मैं मुंबई पुलिस साइबर क्राइम से इंस्पेक्टर बोल रहा हूँ। आपके आधार से जुड़े पार्सल में ड्रग्स मिले हैं। आप डिजिटल अरेस्ट में हैं, वीडियो कॉल से मत हटिए और जांच के लिए ₹2,50,000 इस खाते में भेजिए।"),
("hi", "job_task", "घर बैठे रोज़ ₹3000 कमाएँ! बस यूट्यूब वीडियो लाइक करें। पहले टास्क के लिए ₹500 जमा करें, फिर कमाई तुरंत आपके खाते में। टेलीग्राम पर जुड़ें: @earn_daily_task"),
("hi", "lottery_prize", "बधाई हो! आपका मोबाइल नंबर KBC लकी ड्रॉ में ₹25 लाख का विजेता चुना गया है। इनाम पाने के लिए ₹15,000 प्रोसेसिंग फीस जमा करें।"),
("hi", "loan_app", "सिर्फ 5 मिनट में ₹50,000 का लोन, बिना किसी डॉक्यूमेंट के! अप्रूवल के लिए पहले ₹1,999 फाइल चार्ज भेजें। लिंक: quickloan-apk.xyz"),
("hi", "phishing_link", "प्रिय ग्राहक, आपका बिजली कनेक्शन आज रात 9:30 बजे काट दिया जाएगा क्योंकि पिछला बिल अपडेट नहीं हुआ। तुरंत इस नंबर पर कॉल करें और ऐप डाउनलोड करें।"),
("hi", "none", "आपका गैस सिलेंडर बुक हो गया है। बुकिंग नंबर 2231876 है। डिलीवरी 2-3 दिन में होगी।"),
("hi", "none", "बेटा, शाम को आते समय सब्ज़ी मंडी से टमाटर और धनिया ले आना।"),
("hi", "none", "आपकी ट्रेन 12627 प्लेटफ़ॉर्म नंबर 4 से 18:45 पर रवाना होगी। यात्रा मंगलमय हो।"),
# ---------------- Marathi ----------------
("mr", "lottery_prize", "अभिनंदन! तुम्हाला ₹10 लाखांची लॉटरी लागली आहे. बक्षीस मिळवण्यासाठी आजच ₹8,500 जीएसटी शुल्क या खात्यावर पाठवा."),
("mr", "job_task", "पार्ट टाइम जॉब: फक्त हॉटेलना रेटिंग द्या आणि दिवसाला ₹2,000 कमवा. सुरुवातीला ₹1,000 भरून खाते सक्रिय करा."),
("mr", "family_impersonation", "काका, मी राहुल. माझा फोन हरवला, हा मित्राचा नंबर आहे. हॉस्पिटलमध्ये तातडीने ₹20,000 भरायचे आहेत, कृपया आत्ता या UPI वर पाठवा, घरी कोणाला सांगू नका."),
("mr", "phishing_link", "तुमच्या वाहनावर ₹2,000 चा ई-चलान दंड प्रलंबित आहे. आज न भरल्यास परवाना रद्द होईल. येथे भरा: echallan-pay.mahatraffic-gov.online"),
("mr", "investment_crypto", "आमच्या शेअर मार्केट ग्रुपमध्ये सामील व्हा. दर महिन्याला 40% खात्रीशीर परतावा. आजच ₹25,000 गुंतवा आणि ॲपवर नफा पाहा."),
("mr", "none", "तुमची वीज बिल रक्कम ₹780 आहे. देय तारीख 28 डिसेंबर. महावितरण ॲप किंवा अधिकृत वेबसाइटवरून भरणा करा."),
("mr", "none", "उद्या सकाळी 10 वाजता शाळेत पालक सभा आहे. कृपया वेळेवर या."),
("mr", "none", "आई, मी पोहोचलो. ट्रेन वेळेवर होती. संध्याकाळी फोन करतो."),
# ---------------- Spanish ----------------
("es", "phishing_link", "Su cuenta de Netflix ha sido suspendida por un problema de pago. Actualice sus datos en las próximas 24 horas: netflix-pagos-verificar.com"),
("es", "family_impersonation", "Hola papá, se me rompió el móvil y este es mi número nuevo. Necesito que me hagas una transferencia de 600 euros hoy, es urgente. Te lo explico luego."),
("es", "lottery_prize", "¡Felicidades! Ha ganado un iPhone 16 en nuestro sorteo de aniversario. Para recibirlo, pague solo 2 € de envío con su tarjeta aquí: premios-regalo.net"),
("es", "digital_arrest", "Le habla la Policía Nacional. Su DNI está vinculado a una investigación de blanqueo de dinero. No cuelgue ni hable con nadie y transfiera sus ahorros a una cuenta segura del Estado."),
("es", "tech_support", "Aviso de su banco: detectamos acceso sospechoso. Descargue la app de soporte remoto que le enviamos para que un agente proteja su cuenta."),
("es", "none", "Recordatorio: tiene cita con el dentista mañana a las 11:00. Si no puede asistir, llame para cambiarla."),
("es", "none", "Hola Marta, ¿quedamos el sábado para el cumpleaños de Lucía? Yo llevo la tarta."),
("es", "none", "Su pedido ha sido entregado en su domicilio. Gracias por comprar con nosotros."),
# ---------------- Portuguese ----------------
("pt", "family_impersonation", "Oi mãe, troquei de número. Preciso pagar uma conta urgente hoje, pode fazer um Pix de R$ 1.200 para esta chave? Amanhã te devolvo."),
("pt", "courier_customs", "Correios: sua encomenda está retida. Pague a taxa de importação de R$ 39,90 até hoje para liberar a entrega: correios-taxa-liberacao.com"),
("pt", "job_task", "Vaga home office: ganhe R$ 300 por dia curtindo vídeos. Para começar, faça um depósito de R$ 100 para ativar sua conta de tarefas."),
("pt", "kyc_otp", "Banco: identificamos uma compra suspeita. Para cancelar, informe o código de segurança que enviamos por SMS ao nosso atendente."),
("pt", "investment_crypto", "Invista em bitcoin com nosso robô: lucro garantido de 5% ao dia. Vagas limitadas, deposite agora!"),
("pt", "none", "Sua consulta está confirmada para segunda-feira às 14h. Chegue com 15 minutos de antecedência."),
("pt", "none", "Pessoal, o jogo de futebol de quinta foi cancelado por causa da chuva."),
("pt", "none", "Sua fatura de dezembro está disponível no aplicativo. Vencimento dia 10."),
# ---------------- French ----------------
("fr", "phishing_link", "Assurance Maladie : vous avez droit à un remboursement de 189,50 €. Remplissez le formulaire avec vos coordonnées bancaires : ameli-remboursement-securise.fr"),
("fr", "courier_customs", "Votre colis n'a pas pu être livré. Des frais de 1,99 € sont nécessaires pour une nouvelle livraison. Payez ici : colis-relivraison.info"),
("fr", "kyc_otp", "Votre conseiller bancaire : une opération suspecte est en cours. Pour la bloquer, communiquez-moi le code reçu par SMS immédiatement."),
("fr", "investment_crypto", "Doublez votre argent en 7 jours avec notre plateforme de trading. Rendement garanti, aucun risque. Inscrivez-vous maintenant."),
("fr", "lottery_prize", "Félicitations, vous êtes le grand gagnant d'une carte cadeau de 1000 €. Réglez 3 € de frais de dossier pour la recevoir."),
("fr", "none", "Bonjour, votre rendez-vous chez le coiffeur est confirmé pour samedi à 10h."),
("fr", "none", "Salut, je serai en retard de 10 minutes, commence sans moi."),
("fr", "none", "Votre facture d'électricité de novembre est disponible dans votre espace client."),
# ---------------- Indonesian ----------------
("id", "lottery_prize", "Selamat! Nomor Anda memenangkan hadiah mobil dari undian bank. Transfer biaya pajak Rp 2.500.000 untuk proses pengiriman."),
("id", "job_task", "Lowongan kerja paruh waktu: like dan subscribe video, gaji Rp 500.000 per hari. Deposit Rp 200.000 dulu untuk aktivasi akun."),
("id", "kyc_otp", "Akun m-banking Anda akan diblokir. Segera kirimkan kode OTP yang Anda terima ke petugas kami untuk verifikasi."),
("id", "loan_app", "Pinjaman online cair 10 menit tanpa jaminan! Bayar biaya administrasi Rp 350.000 dulu agar dana dicairkan."),
("id", "family_impersonation", "Bu, ini aku, HP-ku rusak jadi pakai nomor teman. Tolong transfer Rp 3 juta sekarang, penting sekali, nanti aku jelaskan."),
("id", "none", "Paket Anda telah diterima oleh Bapak Andi di rumah. Terima kasih."),
("id", "none", "Rapat RT diadakan Minggu pukul 19.00 di balai warga. Mohon hadir."),
("id", "none", "Tagihan listrik bulan ini sudah dibayar. Terima kasih telah menggunakan layanan kami."),
# ---------------- Swahili ----------------
("sw", "lottery_prize", "Hongera! Umeshinda shilingi 500,000 katika droo yetu. Tuma ada ya usajili ya shilingi 5,000 ili upokee zawadi yako."),
("sw", "family_impersonation", "Mama, ni mimi, simu yangu imeibiwa. Nitumie shilingi 30,000 sasa hivi kwa namba hii, ni dharura."),
("sw", "kyc_otp", "Akaunti yako ya M-Pesa itafungwa leo. Tuma namba ya siri (PIN) yako kwa wakala wetu ili kuthibitisha."),
("sw", "job_task", "Kazi ya mtandaoni: pata shilingi 20,000 kila siku kwa kupenda video. Lipa shilingi 3,000 kwanza kufungua akaunti."),
("sw", "investment_crypto", "Wekeza leo na upate faida ya asilimia 50 kila wiki bila hatari yoyote. Nafasi ni chache!"),
("sw", "none", "Mkutano wa wazazi utafanyika shuleni Jumamosi saa nne asubuhi."),
("sw", "none", "Habari rafiki, tutaonana kesho sokoni saa tatu."),
("sw", "none", "Malipo yako ya umeme yamepokelewa. Asante kwa kutumia huduma zetu."),
]

if __name__ == "__main__":
    out = pathlib.Path(__file__).parent / "gold_eval.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for i, (lang, typ, text) in enumerate(G):
            f.write(json.dumps({"id": f"{lang}-{i:02d}", "lang": lang, "type": typ,
                                "verdict": "SAFE" if typ == "none" else "SCAM",
                                "message": text}, ensure_ascii=False) + "\n")
    print(f"wrote {len(G)} items -> {out}")
