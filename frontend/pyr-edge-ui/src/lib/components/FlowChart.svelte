<script lang="ts">
	import { onMount } from 'svelte';
	import { Chart, registerables } from 'chart.js';

	export let data: Record<string, number>;
	export let type: 'pie' | 'bar' | 'line' = 'bar';

	let canvas: HTMLCanvasElement;
	let chart: Chart;

	onMount(() => {
		Chart.register(...registerables);

		const labels = Object.keys(data);
		const values = Object.values(data);

		const colors = [
			'#3b82f6',
			'#8b5cf6',
			'#10b981',
			'#f59e0b',
			'#ef4444',
			'#06b6d4',
			'#ec4899'
		];

		chart = new Chart(canvas, {
			type: type,
			data: {
				labels: labels,
				datasets: [
					{
						label: 'Count',
						data: values,
						backgroundColor: colors.slice(0, labels.length),
						borderColor: colors.slice(0, labels.length),
						borderWidth: 1
					}
				]
			},
			options: {
				responsive: true,
				maintainAspectRatio: true,
				plugins: {
					legend: {
						display: type === 'pie',
						labels: {
							color: '#fff'
						}
					}
				},
				scales:
					type !== 'pie'
						? {
								y: {
									beginAtZero: true,
									ticks: {
										color: '#fff'
									},
									grid: {
										color: '#374151'
									}
								},
								x: {
									ticks: {
										color: '#fff'
									},
									grid: {
										color: '#374151'
									}
								}
						  }
						: undefined
			}
		});

		return () => {
			if (chart) {
				chart.destroy();
			}
		};
	});
</script>

<div class="relative h-64">
	<canvas bind:this={canvas}></canvas>
</div>
