<script lang="ts">
	import { onMount } from 'svelte';
	import type { ChartConfiguration } from 'chart.js';
	import { api, type OvernightTrace } from '$lib/api';
	import { chartTooltip } from '$lib/chart-setup';
	import ChartCanvas from '$lib/components/charts/ChartCanvas.svelte';
	import WakeDate from '$lib/components/WakeDate.svelte';
	import { localDateIso } from '$lib/date';

	let day = $state(localDateIso());
	let night = $state.raw<OvernightTrace>();
	let error = $state(false);

	async function open(date: string) {
		day = date;
		night = undefined;
		error = false;
		try {
			night = await api.getOvernight(day);
		} catch {
			error = true;
		}
	}
	onMount(() => { void open(localDateIso()); });

	function plot(data: OvernightTrace['hrv'], duration: number, unit: string, color: string): ChartConfiguration<'scatter'> {
		return {
			type: 'scatter',
			data: { datasets: [{ data, backgroundColor: color, pointRadius: 2.6, pointHitRadius: 7 }] },
			options: {
				responsive: true, maintainAspectRatio: false, animation: false,
				plugins: {
					legend: { display: false },
					tooltip: {
						...chartTooltip(color),
						callbacks: { label: ctx => data[ctx.dataIndex].time + ' · ' + ctx.parsed.y + ' ' + unit }
					}
				},
				scales: {
					x: {
						min: 0, max: duration, grid: { color: '#253445' },
						ticks: { color: '#92a9be', stepSize: 1, includeBounds: false,
							callback: value => value + 'h' }
					},
					y: { afterFit: scale => { scale.width = 48; }, grid: { color: '#253445' },
						ticks: { color: '#92a9be', maxTicksLimit: 5 } }
				}
			}
		};
	}
</script>

<svelte:head><title>Analytics · Garmin Stats</title></svelte:head>

<section>
	<header>
		<div>
			<h2>Overnight measurements</h2>
			<p>How do heart rate and HRV vary within the same sleep recording?</p>
		</div>
		<WakeDate {day} select={open} disabled={!night && !error} />
	</header>

	{#if error}
		<p role="alert">Couldn’t load the recording. <button onclick={() => open(day)}>Try again</button></p>
	{:else if !night}
		<p role="status">Reading FIT files…</p>
	{:else}
		{#if night.issues.length}
			<div class="issues">
				<h3>Measurements withheld</h3>
				{#if night.start && night.stop}
					<p>Candidate interval · {night.start.replace('T', ' ')} — {night.stop.replace('T', ' ')} local time</p>
				{/if}
				{#each night.issues as issue}<p>{issue}</p>{/each}
			</div>
		{:else if night.start && night.stop && night.hours}
			<div class="window">
				<span>Recorded sleep</span>
				<strong>{night.start.replace('T', ' ')} — {night.stop.replace('T', ' ')}</strong>
				<span>Local time</span>
			</div>
			<div class="heading">
				<h3>Heart rate <small>bpm</small></h3>
				<span>{night.heart_rate.length} readings</span>
				<span>Median <strong>{night.median_hr} bpm</strong></span>
			</div>
			<ChartCanvas type="scatter" height={156} config={plot(night.heart_rate, night.hours, 'bpm', '#ff9c88')} />
			<div class="heading">
				<h3>Heart rate variability <small>ms</small></h3>
				<span>{night.hrv.length} readings</span>
				<span>Mean <strong>{night.average_hrv} ms</strong></span>
				<span>Garmin summary <strong>{night.garmin_hrv ?? '—'} ms</strong></span>
			</div>
			<ChartCanvas type="scatter" height={156} config={plot(night.hrv, night.hours, 'ms', '#70d7c2')} />
			<p>Hours from recording start. Each dot is one reading. Hover for local time. Only readings from the start up to, but excluding, the stop are plotted.</p>
			<p>These are exploratory measurements. Coverage and workout timing still need validation.</p>
		{/if}

		{#if night.files.length}
			<details open={night.issues.length > 0}>
				<summary>Source files ({night.files.length})</summary>
				<table>
					<thead><tr><th>Archive date</th><th>FIT file</th><th>UTC offsets (h)</th><th>Evidence</th></tr></thead>
					<tbody>
						{#each night.files as file}
							<tr><td>{file.archive}</td><td>{file.name}</td><td>{file.offsets.join(', ') || '—'}</td><td>{file.detail}</td></tr>
						{/each}
					</tbody>
				</table>
			</details>
		{/if}
		{#if night.stages.length}
			<details>
				<summary>Sleep stage markers ({night.stages.length})</summary>
				<table>
					<thead><tr><th>Local time</th><th>Recorded stage</th></tr></thead>
					<tbody>
						{#each night.stages as { time, stage }}
							<tr><td>{time.replace('T', ' ')}</td><td>{stage}</td></tr>
						{/each}
					</tbody>
				</table>
			</details>
		{/if}
	{/if}
</section>

<style>
	section { max-width: 1100px; margin: 16px auto; font-variant-numeric: tabular-nums; }
	header, .heading, .window { display: flex; align-items: center; gap: 20px; }
	header { justify-content: space-between; padding-bottom: 22px; border-bottom: 1px solid #314050; }
	h2 { font-size: 26px; font-weight: 600; color: #edf6fa; }
	p, span, small { font-size: 14px; color: #a0b4c6; font-weight: 400; }
	p { margin-top: 6px; }
	.window { padding: 13px 0; border-bottom: 1px solid #253445; }
	.window strong { font: 14px 'DM Mono', monospace; }
	.heading { margin: 20px 0 10px; }
	h3 { margin-right: auto; font-weight: 600; font-size: 17px; color: #e5eef5; }
	small, span strong { margin-left: 6px; }
	strong { color: #e5eef5; font-weight: 600; }
	.issues { padding: 18px 20px; border-left: 3px solid #dfad6b; background: #1c242e; margin-top: 20px; }
	.issues h3 { color: #f1c188; }
	details { border-top: 1px solid #314050; }
	details:first-of-type { margin-top: 22px; }
	summary, button { cursor: pointer; font-size: 15px; color: #75cdbd; padding: 13px 0; }
	table { text-align: left; width: 100%; font-size: 14px; margin-bottom: 16px; }
	th { color: #95aabb; font-weight: 500; }
	td, th { border-bottom: 1px solid #223242; padding: 8px 12px; }
	td:first-child, td:nth-child(2) { font: 13px 'DM Mono', monospace; }
</style>
