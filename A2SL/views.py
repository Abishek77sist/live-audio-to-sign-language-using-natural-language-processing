from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
import nltk
import re
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from django.contrib.staticfiles import finders
from django.contrib.auth.decorators import login_required

# Try to import googletrans for better translation
try:
    from googletrans import Translator
    GOOGLE_TRANSLATE_AVAILABLE = True
except ImportError:
    GOOGLE_TRANSLATE_AVAILABLE = False

# Enhanced Tamil to English translation dictionary
TAMIL_TO_ENGLISH = {
    # Greetings and Common Phrases (MOST IMPORTANT - PUT FIRST)
    'வணக்கம்': 'hello',
    'vanakkam': 'hello',
    'vannakkam': 'hello',  # Added this variation
    'காலை வணக்கம்': 'good morning',
    'kalai vanakkam': 'good morning',
    'மாலை வணக்கம்': 'good evening',
    'malai vanakkam': 'good evening',
    
    # Questions
    'எப்படி இருக்கிறீர்கள்': 'how are you',
    'eppadi irukkireerkal': 'how are you',
    'எப்படி இருக்க': 'how are you',
    'eppadi iruka': 'how are you',
    'எப்படி': 'how',
    'eppadi': 'how',
    'இருக்க': 'are',
    'iruka': 'are',
    'இருக்கிறீர்கள்': 'are you',
    'irukkireerkal': 'are you',
    'என்ன': 'what',
    'enna': 'what',
    'எங்கே': 'where',
    'enge': 'where',
    'எப்போது': 'when',
    'eppothu': 'when',
    'ஏன்': 'why',
    'yen': 'why',
    'யார்': 'who',
    'yaar': 'who',
    'எவ்வளவு': 'how much',
    'evvalavu': 'how much',
    
    # Courtesy Words
    'நன்றி': 'thank you',
    'nandri': 'thank you',
    'nanni': 'thank you',
    'மன்னிக்கவும்': 'sorry',
    'mannikavum': 'sorry',
    'தயவுசெய்து': 'please',
    'thayavuseithu': 'please',
    'வரவேற்கிறோம்': 'welcome',
    'varaverkkirom': 'welcome',
    
    # Actions
    'வாருங்கள்': 'come',
    'vaarungal': 'come',
    'வா': 'come',
    'vaa': 'come',
    'போங்கள்': 'go',
    'pongal': 'go',
    'போ': 'go',
    'po': 'go',
    'நில்லுங்கள்': 'stop',
    'nillungal': 'stop',
    'நில்': 'stop',
    'nil': 'stop',
    'உட்காருங்கள்': 'sit',
    'utkaarungal': 'sit',
    'உட்கார்': 'sit',
    'utkaar': 'sit',
    'நிற்க': 'stand',
    'nirka': 'stand',
    'தூங்குங்கள்': 'sleep',
    'thoongungal': 'sleep',
    'தூங்கு': 'sleep',
    'thoongu': 'sleep',
    'எழுங்கள்': 'wake up',
    'ezhungal': 'wake up',
    'எழு': 'wake up',
    'ezhu': 'wake up',
    'படியுங்கள்': 'read',
    'padiyungal': 'read',
    'படி': 'read',
    'padi': 'read',
    'எழுதுங்கள்': 'write',
    'ezhuthungal': 'write',
    'எழுது': 'write',
    'ezhuthu': 'write',
    
    # Basic Needs
    'சாப்பிடுங்கள்': 'eat',
    'saapidungal': 'eat',
    'சாப்பிட': 'eat',
    'saapida': 'eat',
    'குடியுங்கள்': 'drink',
    'kudiyungal': 'drink',
    'குடி': 'drink',
    'kudi': 'drink',
    'தண்ணீர்': 'water',
    'thanneer': 'water',
    'தண்ணி': 'water',
    'thanni': 'water',
    'உணவு': 'food',
    'unavu': 'food',
    'சாப்பாடு': 'food',
    'saappaadu': 'food',
    'பால்': 'milk',
    'paal': 'milk',
    'சோறு': 'rice',
    'soru': 'rice',
    'ரொட்டி': 'bread',
    'rotti': 'bread',
    
    # Places
    'வீடு': 'home',
    'veedu': 'home',
    'வீட்டு': 'home',
    'veettu': 'home',
    'பள்ளி': 'school',
    'palli': 'school',
    'கல்லூரி': 'college',
    'kalloori': 'college',
    'அலுவலகம்': 'office',
    'aluvalgam': 'office',
    'மருத்துவமனை': 'hospital',
    'marutthuvamani': 'hospital',
    'கடை': 'shop',
    'kadai': 'shop',
    
    # People
    'அம்மா': 'mother',
    'amma': 'mother',
    'அப்பா': 'father',
    'appa': 'father',
    'அண்ணன்': 'brother',
    'annan': 'brother',
    'அண்ணா': 'brother',
    'anna': 'brother',
    'அக்கா': 'sister',
    'akka': 'sister',
    'தம்பி': 'brother',
    'thambi': 'brother',
    'தங்கை': 'sister',
    'thangai': 'sister',
    'நான்': 'me',
    'naan': 'me',
    'நீ': 'you',
    'nee': 'you',
    'நீங்கள்': 'you',
    'neengal': 'you',
    'அவன்': 'he',
    'avan': 'he',
    'அவள்': 'she',
    'aval': 'she',
    'அவர்': 'he',
    'avar': 'he',
    'அவர்கள்': 'they',
    'avarkal': 'they',
    
    # Emotions
    'சந்தோஷமாக': 'happy',
    'santhoshamaaga': 'happy',
    'சந்தோஷம்': 'happy',
    'santhosham': 'happy',
    'கோபமாக': 'angry',
    'kopamaaga': 'angry',
    'கோபம்': 'angry',
    'kopam': 'angry',
    'கவலையாக': 'worried',
    'kavalaiyaaga': 'worried',
    'கவலை': 'worry',
    'kavalai': 'worry',
    'பயம்': 'fear',
    'payam': 'fear',
    'அழுகு': 'cry',
    'azhugu': 'cry',
    'சிரி': 'laugh',
    'siri': 'laugh',
    
    # Common Verbs
    'பார்': 'see',
    'paar': 'see',
    'கேள்': 'hear',
    'kel': 'hear',
    'சொல்': 'say',
    'sol': 'say',
    'கொடு': 'give',
    'kodu': 'give',
    'வாங்கு': 'take',
    'vaangu': 'take',
    'விளையாடு': 'play',
    'vilaiyaadu': 'play',
    'வேலை': 'work',
    'velai': 'work',
    'ஓடு': 'run',
    'odu': 'run',
    'நட': 'walk',
    'nada': 'walk',
    'நடக்க': 'walk',
    'nadakka': 'walk'
}

def simple_word_tokenize(text):
    """Simple tokenization that doesn't require punkt_tab"""
    words = re.findall(r'\b\w+\b', text.lower())
    return words

def translate_tamil_to_english(text):
    """Translate Tamil words/phrases to English equivalents with better logic"""
    original_text = text.lower().strip()
    translated_text = original_text
    
    # First try Google Translate if available
    if GOOGLE_TRANSLATE_AVAILABLE:
        try:
            translator = Translator()
            result = translator.translate(text, src='ta', dest='en')
            if result and result.text and result.text.lower() != text.lower():
                return result.text.lower()
        except Exception as e:
            print(f"Google Translate error: {e}")
    
    # Dictionary-based translation - Sort by length (longest phrases first)
    sorted_phrases = sorted(TAMIL_TO_ENGLISH.items(), key=lambda x: len(x[0]), reverse=True)
    
    # Check for exact matches first
    if translated_text in TAMIL_TO_ENGLISH:
        return TAMIL_TO_ENGLISH[translated_text]
    
    # Then check for phrase matches
    for tamil_phrase, english_phrase in sorted_phrases:
        if tamil_phrase in translated_text:
            translated_text = translated_text.replace(tamil_phrase, english_phrase)
    
    # If no translation found, return original
    if translated_text == original_text:
        print(f"No translation found for: {text}")
    
    return translated_text

def detect_language(text):
    """Enhanced language detection"""
    tamil_chars = set('அஆஇஈஉஊஎஏஐஒஓஔகஙசஜஞடணதநபமயரலவழளறன்ாிீுூெேைொோௌ்')
    
    text_chars = set(text)
    tamil_char_count = len(text_chars.intersection(tamil_chars))
    
    # Check Tamil script characters
    if tamil_char_count > 0:
        return 'tamil'
    
    # Check romanized Tamil words
    text_lower = text.lower().strip()
    for tamil_word in TAMIL_TO_ENGLISH.keys():
        if tamil_word in text_lower:
            return 'tamil'
    
    return 'english'

def home_view(request):
    return render(request,'home.html')

def about_view(request):
    return render(request,'about.html')

def contact_view(request):
    return render(request,'contact.html')

@login_required(login_url="login")
def animation_view(request):
    if request.method == 'POST':
        original_text = request.POST.get('sen', '').strip()
        
        if not original_text:
            return render(request,'animation.html')
        
        print(f"Original input: '{original_text}'")  # Debug print
        
        # Detect language and translate if needed
        detected_lang = detect_language(original_text)
        print(f"Detected language: {detected_lang}")  # Debug print
        
        if detected_lang == 'tamil':
            # Translate Tamil to English
            text = translate_tamil_to_english(original_text)
            print(f"Translated to: '{text}'")  # Debug print
        else:
            text = original_text
        
        # Use simple tokenization
        words = simple_word_tokenize(text)
        print(f"Tokenized words: {words}")  # Debug print

        # For POS tagging, handle failures gracefully
        try:
            tagged = nltk.pos_tag(words) if words else []
        except:
            tagged = [(word, 'NN') for word in words]

        tense = {}
        tense["future"] = len([word for word in tagged if word[1] == "MD"])
        tense["present"] = len([word for word in tagged if word[1] in ["VBP", "VBZ","VBG"]])
        tense["past"] = len([word for word in tagged if word[1] in ["VBD", "VBN"]])
        tense["present_continuous"] = len([word for word in tagged if word[1] in ["VBG"]])

        # Stopwords to remove
        stop_words = set(["mightn't", 're', 'wasn', 'wouldn', 'be', 'has', 'that', 'does', 'shouldn', 'do', "you've",'off', 'for', "didn't", 'm', 'ain', 'haven', "weren't", 'are', "she's", "wasn't", 'its', "haven't", "wouldn't", 'don', 'weren', 's', "you'd", "don't", 'doesn', "hadn't", 'is', 'was', "that'll", "should've", 'a', 'then', 'the', 'mustn', 'i', 'nor', 'as', "it's", "needn't", 'd', 'am', 'have',  'hasn', 'o', "aren't", "you'll", "couldn't", "you're", "mustn't", 'didn', "doesn't", 'll', 'an', 'hadn', 'whom', 'y', "hasn't", 'itself', 'couldn', 'needn', "shan't", 'isn', 'been', 'such', 'shan', "shouldn't", 'aren', 'being', 'were', 'did', 'ma', 't', 'having', 'mightn', 've', "isn't", "won't"])

        # Remove stopwords and apply lemmatization
        try:
            lr = WordNetLemmatizer()
            filtered_text = []
            for w, p in zip(words, tagged):
                if w not in stop_words:
                    if p[1] in ['VBG', 'VBD', 'VBZ', 'VBN', 'NN']:
                        filtered_text.append(lr.lemmatize(w, pos='v'))
                    elif p[1] in ['JJ', 'JJR', 'JJS', 'RBR', 'RBS']:
                        filtered_text.append(lr.lemmatize(w, pos='a'))
                    else:
                        filtered_text.append(lr.lemmatize(w))
        except:
            # Fallback: just use the words as-is if lemmatization fails
            filtered_text = [w for w in words if w not in stop_words]

        words = filtered_text
        print(f"After stopword removal: {words}")  # Debug print
        
        # Replace 'i' with 'me' for sign language
        temp = []
        for w in words:
            if w == 'i':
                temp.append('me')
            else:
                temp.append(w)
        words = temp

        # Add tense indicators
        probable_tense = max(tense, key=tense.get) if tense else "present"

        if probable_tense == "past" and tense["past"] >= 1:
            words = ["before"] + words
        elif probable_tense == "future" and tense["future"] >= 1:
            if "will" not in words:
                words = ["will"] + words
        elif probable_tense == "present" and tense["present_continuous"] >= 1:
            words = ["now"] + words

        # Find corresponding video files
        final_words = []
        for w in words:
            path = w + ".mp4"
            f = finders.find(path)
            print(f"Looking for video: {path}, Found: {f is not None}")  # Debug print
            
            if not f:
                # If video doesn't exist, split into letters
                for c in w:
                    final_words.append(c)
            else:
                final_words.append(w)
        
        print(f"Final animation words: {final_words}")  # Debug print

        return render(request, 'animation.html', {
            'words': final_words,
            'text': original_text,
            'translated_text': text if detected_lang == 'tamil' else None,
            'detected_language': detected_lang
        })
    else:
        return render(request, 'animation.html')

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('animation')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if 'next' in request.POST:
                return redirect(request.POST.get('next'))
            else:
                return redirect('animation')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect("home")