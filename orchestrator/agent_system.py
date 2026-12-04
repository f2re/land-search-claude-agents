"""Provider-neutral workflow planner; no model, browser or registry clients."""

import copy
from datetime import datetime, timezone
from pathlib import Path

from utils.file_utils import load_json
from utils.validators import validate_client_request

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class WorkflowPlanner:
    """Validate local configuration and prepare tasks for an agent environment.

    A plan is not an execution report. All stages remain pending until a human
    or an independently configured agent environment performs them.
    """

    def __init__(self, config_path=None, *, repository_root=None):
        self.repository_root = Path(repository_root or REPOSITORY_ROOT).resolve()
        path = Path(config_path) if config_path else self.repository_root / "config/agents_config.json"
        self.config = load_json(path)
        if not isinstance(self.config, dict):
            raise ValueError("Корень конфигурации должен быть объектом")
        self._validate_configuration()

    def _validate_configuration(self):
        agents = self.config.get("agents")
        workflow = self.config.get("workflow")
        stages = workflow.get("stages") if isinstance(workflow, dict) else None
        if not isinstance(agents, dict) or not agents:
            raise ValueError("Конфигурация должна содержать непустой объект agents")
        if not isinstance(stages, list) or not stages:
            raise ValueError("Конфигурация должна содержать непустой список workflow.stages")
        for agent_id, agent in agents.items():
            if not isinstance(agent, dict) or not isinstance(agent.get("prompt_path"), str):
                raise ValueError(f"Некорректный prompt_path для {agent_id}")
            if Path(agent["prompt_path"]).is_absolute():
                raise ValueError(f"Путь промпта {agent_id} должен быть относительным")
            path = (self.repository_root / agent["prompt_path"]).resolve()
            if not path.is_relative_to(self.repository_root):
                raise ValueError(f"Промпт {agent_id} выходит за пределы репозитория")
            if not path.is_file() or not path.read_text(encoding="utf-8").strip():
                raise ValueError(f"Промпт {agent_id} отсутствует или пуст: {agent['prompt_path']}")
        seen = set()
        for stage in stages:
            if not isinstance(stage, dict):
                raise ValueError("Каждый этап должен быть объектом")
            name = stage.get("name")
            if not isinstance(name, str) or not name.strip() or name in seen:
                raise ValueError("Имена этапов должны быть непустыми и уникальными")
            members = stage.get("agents")
            if not isinstance(members, list) or not members:
                raise ValueError(f"У этапа {name} нет агентов")
            if any(not isinstance(member, str) or member not in agents for member in members):
                raise ValueError(f"Этап {name} ссылается на неизвестного агента")
            dependencies = stage.get("depends_on", [])
            if not isinstance(dependencies, list) or any(
                not isinstance(dependency, str) or dependency not in seen
                for dependency in dependencies
            ):
                raise ValueError(f"Этап {name} имеет неизвестную, циклическую или более позднюю зависимость")
            if stage.get("parallel", False) is not False:
                raise ValueError(f"План предполагает последовательные этапы: {name}")
            seen.add(name)

    def build_plan(self, client_request):
        valid, error = validate_client_request(client_request)
        if not valid:
            raise ValueError(error)
        stages = []
        for stage in self.config["workflow"]["stages"]:
            item = copy.deepcopy(stage)
            item["status"] = "pending"
            item["instructions"] = [
                self.config["agents"][agent_id]["prompt_path"] for agent_id in stage["agents"]
            ]
            stages.append(item)
        return {
            "schema_version": "2.0",
            "status": "planned",
            "execution_performed": False,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "client_request": copy.deepcopy(client_request),
            "workflow": stages,
            "evidence": [],
            "legal_status": "needs_verification",
            "purchase_rate_percent": None,
            "candidates": [],
            "limitations": [
                "План сформирован локально: модели, браузер, НСПД, ЕГРН и торги не вызывались.",
                "Входные сведения отражают слова заявителя; права, льготы и ставки не подтверждены.",
                "До проверки оснований, участка и актуальных источников документы остаются черновиками.",
            ],
            "next_actions": [
                "Откройте репозиторий в Codex, Antigravity или Claude Code и передайте запрос координатору.",
                "Выполните этапы по docs/WORKFLOW.md с источниками и датами проверки.",
                "Уточните полномочный орган, правовое основание и применимый порядок определения цены.",
            ],
        }
