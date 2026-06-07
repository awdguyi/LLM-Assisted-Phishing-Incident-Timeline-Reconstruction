# Week 15 Error Analysis

Total analyzed: 150
False positives (legitimate predicted as phishing): 5
False negatives (phishing predicted as legitimate): 8

## False Positives

### Email ID 397
**LLM explanation:** This email uses a classic phishing technique: pairing legitimate-sounding business news with an obfuscated redirect URL. The click-tracking parameters and garbled encoding are red flags. The URL likely redirects to credential harvesting, malware, or other malicious content. The lack of personalization and sender info further indicates mass-distribution phishing.
**Email excerpt:** URL: http://www.newsisfree.com/click/-6,8572783,215/ Date: 2002-10-05T03:05:36+01:00*Business:* Billionaire brothers add store to empire for ï¿½750m.

### Email ID 417
**LLM explanation:** Likely malware delivery attempt using a spoofed sender and professional document disguise. The unsolicited attachment with minimal context and generic greeting are classic phishing indicators. High risk of malware infection if opened.
**Email excerpt:** career goals - david porter greetings bill , here is a copy of my career goals . david . - career goals . doc

### Email ID 420
**LLM explanation:** This email uses authority spoofing by referencing a legitimate tech blog (Scripting News) to lend credibility while directing users to click a suspicious link on an unrelated domain. The vague context and obfuscated URL parameters are typical phishing tactics designed to distribute malware or compromise systems.
**Email excerpt:** First seen on Dave Winer's Scrpiting News (www.scripting.com) Details here:http://www.digichapman.com/index.php?permalink=67- Jim

### Email ID 485
**LLM explanation:** This email exhibits hallmark phishing characteristics: extreme vagueness, artificial urgency, lack of personalization, and no legitimate business context. The request for 'approval' without details is a common social engineering tactic to trick recipients into clicking malicious links or revealing credentials.
**Email excerpt:** your approval is requested thank you

### Email ID 499
**LLM explanation:** This email uses a redirect service to obscure the true destination URL while leveraging trusted brand imagery (Yahoo) to deceive users. The obfuscated parameters and redirect pattern are classic phishing indicators from the early 2000s era. High risk of credential theft or malware delivery.
**Email excerpt:** URL: http://www.newsisfree.com/click/-4,8268032,1717/ Date: 2002-09-26T08:22:37+01:00[IMG: http://www.newsisfree.com/Images/fark/yahoonews.gif ([Yahoo])]

## False Negatives

### Email ID 364
**LLM explanation:** This is a legitimate promotional newsletter from Capital FM (a UK radio station) from 1999. It contains standard marketing content about music events, artist news, merchandise sales, and competitions. There are no phishing indicators, credential requests, malware links, or social engineering tactics. The email is benign promotional material.
**Email excerpt:** new on capitalfm . com this is new at http : / / capitalfm . com - extravaganza 1999 - keep up to date with the action . - win notting hill tix - you could be at a special preview ! - live music - all the best gigs from boyzone to the beasties . - s club 7 - get the lowdown on the multimedia sensati

### Email ID 383
**LLM explanation:** This email is a legitimate paid advertisement for ViaSPACE Inc. promoting NASA-commercialized technology ventures. While it is promotional material with clear conflicts of interest, it includes comprehensive disclosures, safe harbor statements, analyst compensation transparency, and explicit investment risk warnings. The content is factual business information without phishing indicators, credential theft attempts, or malicious links. This represents standard venture capital promotion with appropriate legal disclaimers.
**Email excerpt:** commercialization of nasa technology hey , i thought you might like to take a look at viaspace the cohen report viaspace was founded in 1998 as a spin - off of the caltech / nasa jet propulsion laboratory ( jpl ) to transform technologies originally developed for space and defense markets into profi

### Email ID 389
**LLM explanation:** This is a legitimate email server bounce-back notification informing the sender that their message was rejected as unsolicited bulk email (UBE/spam). It is not a phishing attempt but rather an automated system response. Low risk profile as it contains no credential requests, malicious payloads, or suspicious instructions.
**Email excerpt:** considered unsolicited bulk email from you your message to : - > antonioa @ icb . ufmg . br was considered unsolicited bulk e - mail ( ube ) . subject : just to her . . . return - path : our internal reference code for your message is 25973 - 03 . delivery of the email was stopped !

### Email ID 413
**LLM explanation:** This is a legitimate Dutch-language SME business newsletter (KMO-Info) from a business network organization. It contains typical newsletter content including political updates, business advice, financial information, traffic alerts, and SME services. No phishing indicators, credential theft attempts, fraud schemes, or malware delivery vectors are present. The email includes proper authentication elements (organization details, physical address, unsubscribe option) consistent with legitimate bulk business communications.
**Email excerpt:** tweede zit voor demotte - belastingaftrek voor resicokapitaal - effecten aan toonder - enz kmo - info snelnieuws : fortis blokkeerde 150 . 000 bankrekeningen actuele beursinfo - verkeersinfo - sectornieuws - financieel - landbouw - zakenvoorstellen - bijkomende info in het nieuws : tweede zit voor s

### Email ID 418
**LLM explanation:** This is a legitimate B2B wholesale email from Computron (a Dubai-based computer distributor) advertising refurbished Toshiba laptops. While the formatting is poor and the email uses dated technology/products, it contains all proper business disclosures, compliance statements, and contact information. No phishing indicators, credential requests, or malicious links detected. Low risk score reflects only the spam-like nature of unsolicited bulk email rather than malicious intent.
**Email excerpt:** toshiba notebooks toshibafactory refurbishednotebooks " deals of the week " ( see belowtoshiba ) refurbs save cash ! why hesitate getting the best value by getting the exact same equipment , with original manufacturers warranty at a much lower price . money back guarantee , if you are not satisfied 
