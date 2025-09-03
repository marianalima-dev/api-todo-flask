from flask import Flask, request, jsonify

app = Flask(__name__)

# "Banco de dados" em memória
tasks = {}
next_id = 1


def validate_task(payload, partial=False):
    """
    Valida o corpo da requisição.
    - partial=True permite enviar só alguns campos (para PUT/PATCH).
    """
    if not payload or not isinstance(payload, dict):
        return "JSON inválido."

    allowed = {"title", "done", "description"}
    unknown = set(payload.keys()) - allowed
    if unknown:
        return f"Campos não permitidos: {', '.join(sorted(unknown))}"

    if not partial or "title" in payload:
        title = payload.get("title")
        if not isinstance(title, str) or not title.strip():
            return "Campo 'title' é obrigatório e deve ser texto."

    if "done" in payload and not isinstance(payload["done"], bool):
        return "Campo 'done' deve ser booleano (true/false)."

    if "description" in payload and payload["description"] is not None and not isinstance(payload["description"], str):
        return "Campo 'description' deve ser texto."

    return None


@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "todo-api", "version": "1.0"}), 200


@app.route("/tasks", methods=["GET"])
def list_tasks():
    """
    Lista todas as tarefas.
    Suporta filtro opcional ?done=true|false
    """
    done_filter = request.args.get("done")
    items = list(tasks.values())

    if done_filter is not None:
        if done_filter.lower() not in {"true", "false"}:
            return jsonify({"error": "Parâmetro 'done' deve ser true ou false."}), 400
        want = done_filter.lower() == "true"
        items = [t for t in items if t["done"] == want]

    return jsonify(items), 200


@app.route("/tasks", methods=["POST"])
def create_task():
    """
    Cria uma tarefa.
    Exemplo de body:
    { "title": "Estudar Flask", "description": "CRUD básico", "done": false }
    """
    global next_id
    payload_error = validate_task(request.get_json())
    if payload_error:
        return jsonify({"error": payload_error}), 400

    body = request.get_json()
    task = {
        "id": next_id,
        "title": body["title"].strip(),
        "description": body.get("description", "") or "",
        "done": bool(body.get("done", False)),
    }
    tasks[next_id] = task
    next_id += 1
    return jsonify(task), 201


@app.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    task = tasks.get(task_id)
    if not task:
        return jsonify({"error": "Tarefa não encontrada."}), 404
    return jsonify(task), 200


@app.route("/tasks/<int:task_id>", methods=["PUT", "PATCH"])
def update_task(task_id):
    """
    Atualiza uma tarefa (PUT/PATCH).
    Aceita qualquer combinação de: title, description, done
    """
    task = tasks.get(task_id)
    if not task:
        return jsonify({"error": "Tarefa não encontrada."}), 404

    body = request.get_json()
    payload_error = validate_task(body, partial=True)
    if payload_error:
        return jsonify({"error": payload_error}), 400

    if "title" in body:
        task["title"] = body["title"].strip()
    if "description" in body:
        task["description"] = body.get("description", "") or ""
    if "done" in body:
        task["done"] = bool(body["done"])

    return jsonify(task), 200


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    task = tasks.pop(task_id, None)
    if not task:
        return jsonify({"error": "Tarefa não encontrada."}), 404
    return jsonify({"message": "Tarefa removida com sucesso."}), 200


if __name__ == "__main__":
    # debug=True para desenvolvimento (auto-reload)
    app.run(debug=True)
