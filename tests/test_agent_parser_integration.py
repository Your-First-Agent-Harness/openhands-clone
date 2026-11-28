import asyncio

from harness_py.agent import CodeActAgent
from harness_py.events import CmdOutputObservation
from harness_py.runtime import RuntimeContext


class TextModel:
    def __init__(self):
        self.calls = 0

    async def complete(self, messages):
        self.calls += 1
        if self.calls == 1:
            return "```bash\nprintf parsed\n```"
        return "done"


class Runtime:
    async def execute(self, action, context):
        return CmdOutputObservation.create("parsed")


def test_text_model_parser_drives_codeact_loop(tmp_path):
    async def scenario():
        result = await CodeActAgent(TextModel(), Runtime(), max_iterations=3).run(
            "run task", RuntimeContext(tmp_path)
        )
        assert result.status == "finished"
        assert result.iterations == 1
        assert result.history[1].kind == "cmd_run"
        assert result.history[2].output == "parsed"

    asyncio.run(scenario())
