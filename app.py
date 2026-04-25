from flask import Flask, render_template, request, jsonify
import pickle
import google.generativeai as genai
import os, json, io, base64, random, requests

app = Flask(__name__)

try:
    with open('api_key.txt', 'r') as f: api_key_content = f.read().strip()
except: api_key_content = ''

try:
    with open('hf_key.txt', 'r') as f: hf_api_key = f.read().strip()
except: hf_api_key = ''

genai.configure(api_key=api_key_content)
gemini_model = genai.GenerativeModel('gemini-flash-latest')

with open('model.pkl', 'rb') as f:
    data = pickle.load(f)
    clf         = data['model']
    le_category = data['le_category']
    le_mood     = data['le_mood']


def build_logo_prompt(icon_description, predicted_color):
    """Craft a logo-specific prompt using known-good SDXL logo keywords."""
    return (
        # Core subject
        f'{icon_description}, '
        # Strongest style triggers for flat logo output
        f'flat vector logo icon design, '
        f'simple geometric shapes, minimalist corporate logo, '
        f'solid {predicted_color} on pure white background, '
        # Quality/style boosters
        f'SVG icon style, dribbble logo design, brand identity mark, '
        f'clean sharp edges, professional graphic design, '
        f'centered on white, 1:1 composition, '
        # Absolute constraints
        f'single icon only, no text, no letters, no words, '
        f'no complex background, isolated symbol'
    )


NEGATIVE_PROMPT = (
    # Anti-grid / anti-sheet
    'multiple logos, icon sheet, logo grid, icon set, logo collection, '
    'logo variations, tiled, collage, pattern, repeated, duplicates, '
    # Anti-text
    'text, letters, alphabet, words, typography, font, caption, '
    'watermark, signature, label, title, '
    # Anti-photo
    'photograph, photorealistic, realistic, 3d render, 3d model, cgi, '
    'painting, oil painting, sketch, pencil, watercolor, '
    # Anti-complexity
    'dark background, gradient background, textured background, '
    'human, face, portrait, person, body, hands, fingers, '
    'border, frame, shadow, glow, blurry, noisy, low quality, '
    'complex, cluttered, busy, detailed background'
)


FLUX_MODEL = "black-forest-labs/FLUX.1-schnell"


def generate_logo_image(prompt_text):
    """
    Direct HuggingFace Inference API for FLUX.1-schnell using InferenceClient.
    """
    try:
        from huggingface_hub import InferenceClient
        client = InferenceClient(token=hf_api_key)
        
        from PIL import Image
        image = client.text_to_image(prompt_text, model=FLUX_MODEL)
        
        buf = io.BytesIO()
        image.save(buf, format='PNG')
        b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        return f'data:image/png;base64,{b64}'
    except Exception as e:
        print(f'Logo generation error: {e}')
        return None


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    try:
        content  = request.json
        brand    = content.get('brand', '').strip()
        idea     = content.get('idea', '').strip()
        category = content.get('category', '').lower()
        mood     = content.get('mood', '').lower()

        try:    cat_enc  = le_category.transform([category])[0]
        except: cat_enc  = 0
        try:    mood_enc = le_mood.transform([mood])[0]
        except: mood_enc = 0

        predicted_color = clf.predict([[cat_enc, mood_enc]])[0]
        rand_id = random.randint(1000, 9999)

        prompt = (
            "You are a senior brand strategist at a world-class branding agency.\n\n"
            f"BUSINESS TO BRAND:\n"
            f"  Idea: {idea}\n"
            f"  Category: {category}\n"
            f"  Mood: {mood}\n"
            f"  User name (if any): {brand}\n"
            f"  Predicted Brand Color: {predicted_color}\n"
            f"  Session seed: {rand_id}\n\n"
            "STRICT RULES:\n"
            "1. BRAND NAME: 1-2 words, memorable, deeply tied to the business idea. Never generic words like Ember/Onyx/Aura/Lumina.\n"
            "2. SLOGAN: KitKat-level quality. Max 7 words. Directly references the product/service. Must flow naturally.\n"
            "3. TAGLINES: 3 options - (1) short punchy, (2) emotional/aspirational, (3) witty/clever. All tied to the idea.\n"
            "4. ALL outputs must be 100% specific to the business idea above.\n\n"
            "Return ONLY valid JSON - no markdown, no explanation:\n"
            "{\n"
            '    "final_brand_name": "Brand name tied to business idea",\n'
            '    "slogan_english": "World-class slogan max 7 words",\n'
            '    "slogan_tamil": "Natural Tamil translation",\n'
            '    "slogan_hindi": "Natural Hindi translation",\n'
            '    "tagline_1": "Punchy option max 6 words",\n'
            '    "tagline_2": "Emotional aspirational option max 7 words",\n'
            '    "tagline_3": "Witty clever option max 7 words",\n'
            '    "meaning": "Two sentences on why this brand is great.",\n'
            f'    "primary_color_psychology": "Why {predicted_color} fits this business.",\n'
            '    "alternate_color_name": "Good alternate color name.",\n'
            '    "alternate_color_hex": "#hex",\n'
            '    "typography_pairing": "Two Google Fonts for this business.",\n'
            '    "target_audience": "Exact customer profile in one sentence.",\n'
            '    "brand_values": ["Value 1", "Value 2", "Value 3"]\n'
            "}"
        )

        response  = gemini_model.generate_content(prompt)
        text_resp = response.text.strip()

        if '```json' in text_resp:
            text_resp = text_resp.split('```json')[1].split('```')[0]
        elif '```' in text_resp:
            text_resp = text_resp.split('```')[1].split('```')[0]

        try:
            ai_data = json.loads(text_resp.strip())
        except Exception:
            ai_data = {
                'final_brand_name': brand if brand else 'BrandX',
                'slogan_english':   'Born to inspire.',
                'slogan_tamil':     'Artham kondu piranthom.',
                'slogan_hindi':     'Prerna ke liye janme.',
                'tagline_1':        'Quality that speaks.',
                'tagline_2':        'Where vision meets reality.',
                'tagline_3':        'Less talk, more wow.',
                'meaning':          'A brand built for the future.',
                'primary_color_psychology': 'This color suits the brand.',
                'alternate_color_name': 'Charcoal Grey',
                'alternate_color_hex':  '#444444',
                'typography_pairing':   'Outfit & Inter',
                'target_audience':      'Everyone seeking quality.',
                'brand_values':         ['Quality', 'Innovation', 'Trust'],
                'icon_description':     f'a single minimalist icon for a {category} business'
            }

        final_brand_name = ai_data.get('final_brand_name', brand if brand else 'Brand')
        icon_desc   = ai_data.get('icon_description', f'a single minimalist icon representing {category}')
        logo_prompt = build_logo_prompt(icon_desc, predicted_color)
        image_b64   = generate_logo_image(logo_prompt)

        return jsonify({
            'status':          'success',
            'predicted_color': predicted_color,
            'image_b64':       image_b64,
            'ai':              ai_data
        })

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500




@app.route('/regen-logo', methods=['POST'])
def regen_logo():
    """Fast logo-only regeneration endpoint."""
    try:
        content  = request.json
        idea     = content.get('idea', '').strip()
        category = content.get('category', '').lower()
        mood     = content.get('mood', '').lower()
        brand    = content.get('brand', '').strip()

        try:    cat_enc  = le_category.transform([category])[0]
        except: cat_enc  = 0
        try:    mood_enc = le_mood.transform([mood])[0]
        except: mood_enc = 0

        predicted_color = clf.predict([[cat_enc, mood_enc]])[0]

        # Ask Gemini just for an icon description (fast, cheap call)
        icon_prompt = (
            f'For this business: "{idea[:80]}", '
            f'name ONE single physical object icon that represents it. '
            f'Concrete nouns only, no adjectives. Max 5 words. '
            f'Examples: coffee cup, dumbbell, sewing needle, laptop screen, wheat stalk. '
            f'Return ONLY the icon name, nothing else.'
        )
        icon_resp = gemini_model.generate_content(icon_prompt)
        icon_desc = icon_resp.text.strip()[:120]

        logo_prompt = build_logo_prompt(icon_desc, predicted_color)
        image_b64   = generate_logo_image(logo_prompt)

        return jsonify({'image_b64': image_b64})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
