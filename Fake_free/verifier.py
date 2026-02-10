
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

class MLFraudDetector:
    def __init__(self):
        self.model = self._train_model()

    def _train_model(self):
        # Small labeled dataset for training (1 = Real, 0 = Fake)
        data = [
            ("Software Engineer Intern at TechCorp. Python, Java required. Competitive salary.", 1),
            ("Marketing Assistant needed. Work from home. Make $5000/week! No experience.", 0),
            ("Data Analyst role. SQL and Tableau skills. Remote option available.", 1),
            ("Easy money! Wire transfer processing agent needed. Keep 10% of funds.", 0),
            ("Customer Service Representative. Full-time, benefits included. Apply now.", 1),
            ("Mystery Shopper needed. We send you a check, you deposit it. Fast cash.", 0),
            ("Junior Developer. React and Node.js. 3 months contract.", 1),
            ("Personal Assistant for wealthy businessman. Pay upfront. Bank details needed.", 0),
            ("Graphic Designer. Portfolio required. Photoshop and Illustrator.", 1),
            ("Investment opportunity. Double your money in 24 hours. Guaranteed returns.", 0),
            ("Administrative Assistant. Office management and scheduling.", 1),
            ("Processing fee required for job application. Immediate hiring.", 0),
            ("Frontend Developer. HTML, CSS, JavaScript. Entry level.", 1),
            ("Click ads to earn money. Unlimited earning potential. Sign up fee.", 0),
            ("Project Manager. Agile methodology. PMP certification preferred.", 1)
        ]
        
        df = pd.DataFrame(data, columns=['text', 'label'])
        
        # Create a pipeline: Text -> TF-IDF -> Naive Bayes
        model = make_pipeline(TfidfVectorizer(), MultinomialNB())
        model.fit(df['text'], df['label'])
        
        return model

    def verify_job(self, title, description, company_name):
        text = f"{title} {description} {company_name}"
        
        # Predict probability of being REAL (class 1)
        # predict_proba returns [[prob_0, prob_1]]
        probability = self.model.predict_proba([text])[0][1]
        
        # Convert to 0-100 score
        score = int(probability * 100)
        
        # Determine status
        if score >= 80:
            status = "Verified"
        elif score >= 50:
            status = "Suspicious"
        else:
            status = "Fake"
            
        # Generate dynamic flags based on keywords for explanation (ML explains logic less well)
        flags = []
        if score < 80:
            flags.append(f"AI Model Confidence: Low ({score}%)")
            if "fee" in text.lower() or "money" in text.lower() or "cash" in text.lower():
                flags.append("Contains high-risk financial keywords")
        
        return {
            "score": score,
            "status": status,
            "flags": flags
        }
