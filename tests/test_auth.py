def test_login_pagina_carrega(client):
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Login' in response.data

def test_login_com_sucesso(client):
    response = client.post('/login', data={
        'email': 'teste@teste.com',
        'senha': '123456'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Dashboard' in response.data

def test_login_falha(client):
    response = client.post('/login', data={
        'email': 'teste@teste.com',
        'senha': 'senha_errada'
    }, follow_redirects=True)
    assert b'Credenciais' in response.data