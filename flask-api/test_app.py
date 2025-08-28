import pytest
from app import app, analyze_text

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    """Статус сервиса"""
    response = client.get('/health')
    assert response.status_code == 200
    assert response.data.decode('utf-8') == 'OK'

def test_analyze_empty_text(client):
    """Тест пустого текста"""
    response = client.post('/analyze', json={'text': ''})
    assert response.status_code == 400
    assert 'error' in response.get_json()

def test_analyze_short_text(client):
    """Тест короткого текста (менее 3 слов)"""
    response = client.post('/analyze', json={'text': 'Hello'})
    assert response.status_code == 200
    result = response.get_json()
    assert result['sentiment'] == 'short'
    assert result['color'] == '#eeeeee'

def test_analyze_english_positive(client):
    """Тест английского текста с положительной тональностью"""
    response = client.post('/analyze', json={'text': 'I love this product! It is amazing!'})
    assert response.status_code == 200
    result = response.get_json()
    assert result['sentiment'] == 'positive'
    assert result['score'] > 0.5
    assert result['color'] == '#d4edda'

def test_analyze_english_negative(client):
    """Тест английского текста с отрицательной тональностью"""
    response = client.post('/analyze', json={'text': 'I hate this product! It is terrible!'})
    assert response.status_code == 200
    result = response.get_json()
    assert result['sentiment'] == 'negative'
    assert result['score'] > 0.5
    assert result['color'] == '#f8d7da'

def test_analyze_russian_positive(client):
    """Тест русского текста с положительной тональностью"""
    response = client.post('/analyze', json={'text': 'Это отличный продукт! Мне очень нравится!'})
    assert response.status_code == 200
    result = response.get_json()
    assert result['sentiment'] == 'positive'
    assert result['score'] > 0.5
    assert result['color'] == '#d4edda'

def test_analyze_russian_negative(client):
    """Тест русского текста с отрицательной тональностью"""
    response = client.post('/analyze', json={'text': 'Это ужасный продукт! Мне очень не нравится!'})
    assert response.status_code == 200
    result = response.get_json()
    assert result['sentiment'] == 'negative'
    assert result['score'] > 0.5
    assert result['color'] == '#f8d7da'

def test_analyze_russian_neutral(client):
    """Тест русского текста с нейтральной тональностью"""
    response = client.post('/analyze', json={'text': 'Это обычный продукт. Ничего особенного.'})
    assert response.status_code == 200
    result = response.get_json()
    assert result['sentiment'] == 'neutral'
    assert result['color'] == '#e0e0e0'

def test_analyze_unknown_language(client):
    """Тест текста на неподдерживаемом языке"""
    response = client.post('/analyze', json={'text': 'L’organisation de l’événement était parfaite.'})
    assert response.status_code == 200
    result = response.get_json()
    assert result['sentiment'] == 'unsupported'
    assert result['color'] == '#ffffff'

def test_analyze_batch(client):
    """Тест пакетной обработки"""
    texts = [
        'I love this!',
        'Это действительно ужасный продукт!',
        'Short text',
        'Vielen Dank für Ihre Hilfe!'
    ]
    response = client.post('/analyze_batch', json={'texts': texts})
    assert response.status_code == 200
    results = response.get_json()
    assert len(results) == 4
    assert results[0]['sentiment'] == 'positive'
    assert results[1]['sentiment'] == 'negative'
    assert results[2]['sentiment'] == 'short'
    assert results[3]['sentiment'] == 'unsupported'

def test_options_request(client):
    """Тест OPTIONS запроса"""
    response = client.options('/analyze')
    assert response.status_code == 200
    assert response.get_json()['status'] == 'ok'

def test_analyze_text_directly():
    """Тест функции analyze_text напрямую"""
    # Тест английского текста
    result = analyze_text('This product is excellent!')
    assert result['sentiment'] == 'positive'
    
    # Тест русского текста
    result = analyze_text('Великолепное исполнение этой партии!')
    assert result['sentiment'] == 'positive'
    
    # Тест короткого текста
    result = analyze_text('man!')
    assert result['sentiment'] == 'short'
    
    # Тест неизвестного языка
    result = analyze_text('Merci beaucoup pour votre gentillesse.')
    assert result['sentiment'] == 'unsupported'