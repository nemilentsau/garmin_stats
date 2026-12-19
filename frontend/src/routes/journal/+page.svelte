<script lang="ts">
	import { onMount } from 'svelte';
	import { beforeNavigate } from '$app/navigation';
	import { api, ApiError, type MorningEntry, type MorningRevision } from '$lib/api';
	import { addDays, localDateIso } from '$lib/date';
	import WakeDate from '$lib/components/WakeDate.svelte';

	const ratings = ['fatigue', 'soreness'] as const;
	const scale = ['None', 'Mild', 'Moderate', 'High', 'Severe'];
	const context = [
		['illness', 'Illness'], ['injury', 'Injury'],
		['travel_or_altitude', 'Travel or altitude'], ['unusual_stress', 'Unusual stress']
	] as const;
	let day = $state(localDateIso());
	let history = $state<MorningRevision[]>([]);
	let entry = $state<MorningEntry>({});
	let loading = $state(true);
	let saving = $state(false);
	let dirty = $state(false);
	let error = $state('');
	let loaded = $state(false);

	beforeNavigate(({ cancel, willUnload }) => {
		if (dirty && (willUnload || !confirm('Discard unsaved changes?'))) cancel();
	});

	async function open(date: string) {
		if (dirty && !confirm('Discard unsaved changes?')) return;
		loading = true;
		loaded = dirty = false;
		day = date;
		error = '';
		history = [];
		try {
			history = await api.getMorning(day);
			entry = { ...history[0]?.entry };
			loaded = true;
		} catch {
			error = 'Unable to load this morning. Check the local server and try again.';
		} finally {
			loading = false;
		}
	}

	async function save(event: SubmitEvent) {
		event.preventDefault();
		if (saving || !dirty) return;
		saving = true;
		error = '';
		try {
			const saved = await api.saveMorning(day, {
				expected_revision: history[0]?.revision ?? 0, entry
			});
			history = [saved, ...history];
			entry = { ...saved.entry };
			dirty = false;
		} catch (e) {
			error = e instanceof ApiError && typeof e.body === 'object' && e.body &&
				'detail' in e.body && typeof e.body.detail === 'string'
				? e.body.detail : 'Unable to save this morning. Your changes are still here.';
		} finally {
			saving = false;
		}
	}
	onMount(() => { void open(localDateIso()); });
</script>

<svelte:head><title>Journal · Garmin Stats</title></svelte:head>

<section>
	<header>
		<div>
			<h2>Morning check-in</h2>
			<p>Record how you felt on waking, before exercise. Skip anything you’re unsure about.</p>
		</div>
		<WakeDate {day} select={open} disabled={loading || saving} />
	</header>

	{#if loading}
		<p role="status">Loading morning…</p>
	{:else if !loaded}
		<p role="alert">{error} <button onclick={() => open(day)}>Retry</button></p>
	{:else}
		<form onsubmit={save} oninput={() => dirty = true}>
			<fieldset disabled={saving}>
				{#each ratings as key}
					<div class="row">
						<h3 id={key}>{key === 'fatigue' ? 'Fatigue' : 'Muscle soreness'}</h3>
						<div class="choices" role="group" aria-labelledby={key}>
							{#each scale as label, index}
								<button type="button" aria-pressed={entry[key] === index + 1}
									onclick={() => {
										entry[key] = entry[key] === index + 1 ? null : index + 1;
										dirty = true;
									}}><b>{index + 1}</b>{label}</button>
							{/each}
						</div>
					</div>
				{/each}
				<div class="row">
					<div><h3>Alcohol</h3><p>Since your previous wake-up</p></div>
					<div class="drinks">
						<button type="button" aria-pressed={entry.drinks === 0}
							onclick={() => {
								entry.drinks = entry.drinks === 0 ? null : 0;
								entry.last_drink_local = null;
								dirty = true;
							}}>No drinks</button>
						<label><input type="number" min="0" step="any" placeholder="—" value={entry.drinks ?? ''}
							oninput={(e) => {
								entry.drinks = e.currentTarget.value === '' ? null : e.currentTarget.valueAsNumber;
								if (!entry.drinks) entry.last_drink_local = null;
							}} /> drinks</label>
						{#if entry.drinks && entry.drinks > 0}
							<label>Last drink <input type="datetime-local" min={addDays(day,-1) + 'T00:00'}
								max={day + 'T23:59'} value={entry.last_drink_local ?? ''}
								oninput={(e) => entry.last_drink_local = e.currentTarget.value || null} /></label>
						{/if}
					</div>
				</div>
				<div class="row">
					<div><h3>Other context</h3><p>Since your previous wake-up</p></div>
					<div class="context">
						{#each context as [key, label]}
							<label>{label}
								<select bind:value={entry[key]} onchange={() => dirty = true}>
									<option value={null}>Unknown</option>
									<option value={true}>Yes</option>
									<option value={false}>No</option>
								</select>
							</label>
						{/each}
					</div>
				</div>
				<div class="row">
					<label for="note">Notes</label>
					<textarea id="note" rows="2" placeholder="Anything else that may have mattered?"
						value={entry.note ?? ''} oninput={(e) => entry.note = e.currentTarget.value || null}></textarea>
				</div>
			</fieldset>
			{#if error}<p role="alert">{error}</p>{/if}
			<footer>
				<p role="status">
					{#if dirty}Unsaved changes
					{:else if history.length}Saved {new Date(history[0].recorded_at).toLocaleString()} · Revision {history[0].revision}
					{:else}No entry for this morning{/if}
				</p>
				<button class="save" disabled={!dirty || saving}>{saving ? 'Saving…' : history.length ? 'Save changes' : 'Save check-in'}</button>
			</footer>
		</form>
	{/if}
</section>

<style>
	section { max-width: 1020px; margin: 4px auto; }
	header, footer, .drinks, .drinks label { display: flex; align-items: center; gap: 16px; }
	header, footer { justify-content: space-between; }
	header { padding-bottom: 16px; border-bottom: 1px solid #314050; }
	h2 { font-size: 26px; font-weight: 600; color: #edf6fa; }
	p { font-size: 14px; color: #95aabb; margin-top: 4px; }
	.row { display: grid; grid-template-columns: 25% 1fr; gap: 12px; align-items: center;
		padding: 12px 0; border-bottom: 1px solid #223242; }
	h3, label[for="note"] { font-size: 16px; font-weight: 600; color: #e3edf5; }
	.choices, .context { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }
	.context { grid-template-columns: repeat(4, 1fr); }
	.context label, .drinks label { font-size: 14px; }
	.drinks label { gap: 8px; }
	select { display: block; width: 100%; margin-top: 6px; }
	button, input, select, textarea { background: #142131; color: #d0dee9; font-size: 14px;
		color-scheme: dark; border-radius: 7px; border: 1px solid #2a4053; padding: 7px 12px; }
	button, select { cursor: pointer; }
	button:hover:enabled, select:hover { border-color: #5bb5a6; }
	button[aria-pressed="true"] { border-color: #5bb5a6; background: #173538; color: #93edda; }
	b { display: block; font: 500 19px 'DM Mono', monospace; margin-bottom: 3px; }
	input[type="number"] { width: 84px; }
	textarea { resize: vertical; }
	footer { padding-top: 14px; }
	.save { background: #71caba; color: #0d2229; border: none; font-weight: 600; padding: 11px 20px; }
	.save:disabled { opacity: .55; cursor: default; }
	[role="alert"] { color: #ffb696; margin-top: 14px; }
</style>
