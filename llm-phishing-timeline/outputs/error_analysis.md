# Week 15 Error Analysis

Total analyzed: 100
False positives (legitimate predicted as phishing): 2
False negatives (phishing predicted as legitimate): 0

## False Positives

### Email ID 75
**LLM explanation:** This appears to be a malicious redirect email disguised as news content. The obfuscated URL and suspicious numeric parameters are characteristic of phishing/malware delivery campaigns. The newsisfree.com domain is a known vector for malicious redirects. High risk of malware infection or credential theft if link is followed.
**Email excerpt:** URL: http://www.newsisfree.com/click/-4,8260640,1717/ Date: 2002-09-26T02:16:22+01:00(Arizona Republic)

### Email ID 94
**LLM explanation:** This email exhibits classic phishing characteristics: unsolicited promotional offer used as lure, suspicious non-official domain links designed to harvest credentials or deliver malware, incoherent messaging structure, and deliberate crude content to evade filters. The sender information and technical presentation indicate a malicious campaign.
**Email excerpt:** > Special Bonus with your order, you will receive > 10 Original 1980 Topps Star Wars/Empire Strikes > Back Collector Cards Absultely Free! > These are Original 1980 Topps Star Wars/Empire > Strikes Back Collector Cards from 22 years ago! Not reprints!I have a complete Blue and Red set (series 1 & 2 

## False Negatives

No false negatives found.