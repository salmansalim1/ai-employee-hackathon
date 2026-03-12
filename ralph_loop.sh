#!/bin/bash
# ralph_loop.sh — Autonomous task completion loop

VAULT="/mnt/f/M SALMAN DESINGA/AI_Employee_Hackathon/AI_Employee_Vault"
MAX_ITERATIONS=10
iteration=0

echo "🤖 Ralph Wiggum Loop Starting..."

while [ $iteration -lt $MAX_ITERATIONS ]; do
    iteration=$((iteration + 1))
    echo ""
    echo "=== Iteration $iteration/$MAX_ITERATIONS ==="

    # Count files in Needs_Action (excluding TEST file)
    file_count=$(ls "$VAULT/Needs_Action" | grep -c "\.md$" || true)
    echo "📋 Tasks remaining: $file_count"

    if [ $file_count -eq 0 ]; then
        echo "✅ All tasks complete! TASK_COMPLETE"
        echo "TASK_COMPLETE" > "$VAULT/Updates/status.md"
        break
    fi

    echo "🧠 Processing tasks..."

    # Use gemini with piped input (non-interactive)
    echo "Check Needs_Action folder. For each .md file: read it, create a PLAN in Plans folder, move sensitive actions to Pending_Approval, update Dashboard.md. Reply with DONE when finished." | gemini

    echo "⏳ Waiting 5 seconds..."
    sleep 5
done

echo "🏁 Ralph Loop finished after $iteration iterations"
