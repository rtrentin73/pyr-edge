<script lang="ts">
	export let title: string;
	export let value: string;
	export let icon: string;
	export let color: 'blue' | 'purple' | 'green' | 'yellow' = 'blue';

	const colorClasses = {
		blue: 'bg-blue-900 border-blue-700 text-blue-200',
		purple: 'bg-purple-900 border-purple-700 text-purple-200',
		green: 'bg-green-900 border-green-700 text-green-200',
		yellow: 'bg-yellow-900 border-yellow-700 text-yellow-200'
	};
</script>

<div class="card {colorClasses[color]} border-2">
	<div class="flex items-center justify-between">
		<div>
			<p class="text-sm opacity-75">{title}</p>
			<p class="text-3xl font-bold mt-2">{value}</p>
		</div>
		<div class="text-5xl opacity-50">{icon}</div>
	</div>
</div>
