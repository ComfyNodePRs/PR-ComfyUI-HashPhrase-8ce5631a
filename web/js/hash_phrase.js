import { app } from "/scripts/app.js";

const NODE_ID = "HashPhrase_HashPhrase";
const MAX_SEPARATOR_LENGTH = 32;

app.registerExtension({
    name: "ComfyUI.HashPhrase",
    nodeCreated(node) {
        if (node.comfyClass !== NODE_ID) {
            return;
        }

        const widget = node.widgets?.find(({ name }) => name === "separator");
        if (!widget) {
            return;
        }

        const truncate = (value) => String(value).slice(0, MAX_SEPARATOR_LENGTH);
        const originalCallback = widget.callback;
        widget.callback = function (value, ...args) {
            const truncated = truncate(value);
            if (widget.value !== truncated) {
                widget.value = truncated;
            }
            originalCallback?.call(this, truncated, ...args);
        };

        const input = widget.element ?? widget.inputEl;
        if (input) {
            input.maxLength = MAX_SEPARATOR_LENGTH;
            input.value = truncate(input.value);
            input.addEventListener("input", () => {
                if (input.value.length > MAX_SEPARATOR_LENGTH) {
                    input.value = truncate(input.value);
                    widget.value = input.value;
                }
            });
        }
    },
});
