<script lang="ts">
	import type { Snippet } from 'svelte';

	let { title, description, children }: {
		title: string;
		description: string;
		children: Snippet;
	} = $props();
</script>

<svelte:head>
	<title>{title} · Garmin Stats</title>
</svelte:head>

<section>
	<svg aria-hidden="true" width="48" height="48" viewBox="0 0 48 48" fill="none"
		stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
		{@render children()}
	</svg>
	<h2>{title}</h2>
	<p>{description}</p>
</section>

<style>
	section {
		margin: clamp(64px, 20vh, 220px) auto 0;
		max-width: 42ch;
		text-align: center;
	}

	svg {
		margin: 0 auto 16px;
		color: #5bb5a6;
	}

	h2 {
		color: #e8f0f5;
		font-size: 24px;
		font-weight: 600;
	}

	p {
		margin-top: 8px;
		color: #95aabb;
		font-size: 15px;
		line-height: 1.6;
	}
</style>
