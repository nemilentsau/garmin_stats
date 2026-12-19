<script lang="ts">
	import { addDays, isIsoDateString, localDateIso } from '$lib/date';

	let { day, select, disabled = false }: {
		day: string;
		select: (date: string) => void;
		disabled?: boolean;
	} = $props();

	function change(input: HTMLInputElement) {
		const value = input.value;
		input.value = day;
		if (isIsoDateString(value) && value <= localDateIso() && value !== day) select(value);
	}
</script>

<div>
	<label for="wake-day">Wake date</label>
	<button aria-label="Previous day" {disabled} onclick={() => select(addDays(day, -1))}>‹</button>
	<input id="wake-day" type="date" value={day} max={localDateIso()} {disabled}
		onchange={(event) => change(event.currentTarget)} />
	<button aria-label="Next day" disabled={disabled || day >= localDateIso()}
		onclick={() => select(addDays(day, 1))}>›</button>
	<button class="today" disabled={disabled || day === localDateIso()}
		onclick={() => select(localDateIso())}>Today</button>
</div>

<style>
	div { display: flex; align-items: center; gap: 4px; }
	label { margin-right: 8px; color: #95aabb; font-size: 14px; }
	input, button { color-scheme: dark; background: #142131; color: #dbe8f0; border: 1px solid #2a4053;
		border-radius: 6px; height: 36px; padding: 0 10px; cursor: pointer; }
	input { font: 14px 'DM Mono', monospace; }
	button { font-size: 20px; }
	button:hover:enabled { border-color: #5bb5a6; }
	button:disabled { opacity: .45; cursor: default; }
	.today { font-size: 14px; color: #80d5c6; }
</style>
