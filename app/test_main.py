def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_crear_tarea(client):
    response = client.post("/tasks", json={"title": "Comprar leche", "description": "Leche entera"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Comprar leche"
    assert data["description"] == "Leche entera"
    assert data["completed"] is False


def test_listar_tareas_vacio(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_listar_tareas_con_datos(client):
    client.post("/tasks", json={"title": "Tarea 1"})
    client.post("/tasks", json={"title": "Tarea 2"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_obtener_tarea(client):
    creada = client.post("/tasks", json={"title": "Buscar esta tarea"})
    task_id = creada.json()["id"]
    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Buscar esta tarea"


def test_obtener_tarea_no_existe(client):
    response = client.get("/tasks/9999")
    assert response.status_code == 404


def test_eliminar_tarea(client):
    creada = client.post("/tasks", json={"title": "Eliminar esta"})
    task_id = creada.json()["id"]
    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_eliminar_tarea_no_existe(client):
    response = client.delete("/tasks/9999")
    assert response.status_code == 404


# Parte 5 - Prueba del endpoint adicional PUT /tasks/{id}
def test_actualizar_tarea(client):
    creada = client.post("/tasks", json={"title": "Tarea original"})
    task_id = creada.json()["id"]
    response = client.put(
        f"/tasks/{task_id}",
        json={"title": "Titulo actualizado", "completed": True},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Titulo actualizado"
    assert data["completed"] is True


def test_actualizar_tarea_no_existe(client):
    response = client.put("/tasks/9999", json={"completed": True})
    assert response.status_code == 404
