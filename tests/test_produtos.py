def test_acesso_produtos_sem_login(client):
    response = client.get('/produtos', follow_redirects=True)
    assert b'Login' in response.data

def test_acesso_produtos_com_login(client):
    client.post('/login', data={
        'email': 'teste@teste.com',
        'senha': '123456'
    })
    response = client.get('/produtos')
    assert response.status_code == 200
    assert b'Gest' in response.data