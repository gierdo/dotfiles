-- Native multicursor (nvim 0.13+). See `:help multicursor`.
-- Built-ins: Q (toggle cursor), zq{motion}, {Visual}Q, q= (follow mode),
-- <C-LeftMouse> (toggle at click), ]C / [C (jump), CTRL-L (clear), gQ (restore),
-- g CTRL-A (counter).

local mc_ns = vim.api.nvim_create_namespace("nvim.multicursor")

local function has_cursors()
  return #vim.api.nvim_buf_get_extmarks(0, mc_ns, 0, -1, { limit = 1 }) > 0
end

-- Add a cursor above/below the main cursor.
vim.keymap.set("n", "<c-up>", "1Qk", { desc = "New cursor above" })
vim.keymap.set("n", "<c-down>", "1Qj", { desc = "New cursor below" })

-- Toggle a cursor at the current position.
vim.keymap.set("n", "<c-q>", "Q", { desc = "Toggle cursor" })

-- Jump to the next word under cursor without adding a cursor.
vim.keymap.set("n", "<c-s>", "*", { desc = "Skip to next match" })

-- Rotate the main cursor.
vim.keymap.set("n", "<c-left>", "]C", { desc = "Select next cursor" })
vim.keymap.set("n", "<c-right>", "[C", { desc = "Select previous cursor" })

-- Clear cursors with <esc>, otherwise default behavior.
vim.keymap.set("n", "<esc>", function()
  if has_cursors() then
    vim.api.nvim_buf_clear_namespace(0, mc_ns, 0, -1)
    return ""
  end
  return "<esc>"
end, { expr = true, desc = "Clear cursors" })

-- Cursor look.
vim.api.nvim_set_hl(0, "MCursor", { link = "Cursor", default = true })
vim.api.nvim_set_hl(0, "MCursorVisual", { link = "Visual", default = true })
