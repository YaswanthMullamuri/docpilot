from unittest.mock import MagicMock, patch

import app.tools as tools


def test_embed_records_model_on_observation():
    with patch.object(tools, "openai_client") as oc, patch.object(tools, "get_client") as gc:
        oc.return_value.embeddings.create.return_value.data = [MagicMock(embedding=[0.1, 0.2])]
        assert tools.embed("hello") == [0.1, 0.2]
        gc.return_value.update_current_generation.assert_called_once_with(model=tools.EMBED_MODEL)
