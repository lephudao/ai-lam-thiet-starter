# Nối Antigravity với Blender (máy Mac). Chạy từng dòng trong Terminal.
# Xong thì tắt hẳn Antigravity rồi mở lại để nó nhận MCP.
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone --branch v1.0.3 https://projects.blender.org/lab/blender_mcp.git ~/blender_mcp
agy mcp add blender ~/.local/bin/uv --directory ~/blender_mcp/mcp run blender-mcp
