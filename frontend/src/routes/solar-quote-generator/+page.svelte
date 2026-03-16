<script lang="ts">
  import { Card, CardContent, CardHeader, CardTitle } from '$lib/components/ui/card';
  import { Input } from '$lib/components/ui/input';
  import { Label } from '$lib/components/ui/label';
  import { Button } from '$lib/components/ui/button';
  import { Select, SelectContent, SelectItem, SelectTrigger} from '$lib/components/ui/select';
  import { Table, TableHead, TableRow, TableCell, TableBody } from '$lib/components/ui/table';
	import { number } from 'mathjs';
  import axios from 'axios';
  // import { LineChart } from '$lib/components/ui/chart';

  type PPAProjectionRow = {
    system_size: number;
    no_of_panels: number;
  };

  type InstalmentProjectionRow = {
    system_size: number;
    no_of_panels: number;
  };

  let postcode = $state("47100");
  let monthlyBill = $state(1000);
  let peakPower = $state(40);
  let operationHours = $state("0800-1700");
  let powerFactor = $state(0.9);
  let loadFactor = $state(0.9);
  let ctRating = $state("");
  let tariffCategory = $state('B');

  let apiToken = '';
  let forecastResult = $state(null);
  let ppaProjection: PPAProjectionRow[] = $state([
    { system_size: 5, no_of_panels: 20 },
    { system_size: 10, no_of_panels: 40 },
  ]);
  let instalmentProjection: InstalmentProjectionRow[] = $state([
    { system_size: 5, no_of_panels: 20 },
    { system_size: 10, no_of_panels: 40 },
  ]);;
  let peakSunHoursData = $state([]);
  const FORECAST_BASE_URL = 'https://dev-api.rooftop.my';

  async function fetchApiToken() {
    try {
      const response = await fetch(`${FORECAST_BASE_URL}/token`, { method: 'POST' });
      const tokenRes = await response.json();
      apiToken = tokenRes.access_token;
      console.log('API Token:', tokenRes);
    } catch (error) {
      console.error('Failed to fetch API token:', error);
    }
  }

  async function generateQuote() {
    if (!apiToken) {
      await fetchApiToken();
    }

    const params = {
      address: postcode,
      'monthly-bill': monthlyBill,
      'peak-power-demand': peakPower,
      'tariff-category': tariffCategory,
      'operation-hours': operationHours,
      'power-factor': powerFactor,
      'load-factor': loadFactor,
      'ct-rating': ctRating,
    };

    // Convert all values in params to strings
    const stringParams = Object.fromEntries(
      Object.entries(params).map(([key, value]) => [key, String(value)])
    );

    // Construct query string from params
    const queryString = new URLSearchParams(stringParams).toString();


    try {
      const response = await fetch(`${FORECAST_BASE_URL}?${queryString}`, {
        method: 'GET',
        headers: {
          Authorization: `Bearer ${apiToken}`,
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      forecastResult = result;

      // Extract PPA and Instalment projections
      ppaProjection = result[0].projection;
      instalmentProjection = result[1].projection;

      // Extract peak sun hours data
      peakSunHoursData = result[0].monthly_data.peak_sun_hours;
    } catch (error) {
      console.error('Failed to fetch forecast:', error);
    }
  }
</script>

<div class="flex-col text-center">
  <h1 class="text-4xl font-bold mb-6 mt-7">Solar Quote Generator</h1>
  <h3 class="text-sm text-muted-foreground mb-4">
    Generate quote using TNB bill data. This is the same as what we have on our website, so only estimates the CT rating based on peak power demand and energy consumption.
  </h3>
</div>

<div class="grid grid-cols-1 gap-4 md:gap-6">
  <Card class="rounded-md glass-card">
    <CardContent>
      <div class="mb-4">
        <Label for="postcode">Postcode</Label>
        <Input id="postcode" type="text" bind:value={postcode} class="w-full" />
      </div>
      <div class="mb-4">
        <Label for="monthlyBill">Monthly Electric Bill (RM)</Label>
        <Input id="monthlyBill" type="number" bind:value={monthlyBill} class="w-full" />
      </div>
      <div class="mb-4">
        <Label for="peakPower">Peak Power Demand (kW)</Label>
        <Input id="peakPower" type="number" bind:value={peakPower} class="w-full" />
      </div>
      <div class="mb-4">
        <Label for="operationHours">Operation Hours Per Day</Label>
        <Input id="operationHours" type="number" bind:value={operationHours} class="w-full" />
      </div>
      <div class="mb-4">
        <Label for="powerFactor">Power Factor</Label>
        <Input id="powerFactor" type="number" bind:value={powerFactor} class="w-full" />
      </div>
      <div class="mb-4">
        <Label for="loadFactor">Load Factor</Label>
        <Input id="loadFactor" type="number" bind:value={loadFactor} class="w-full" />
      </div>
      <div class="mb-4">
        <Label for="ctRating">CT Rating</Label>
        <Select bind:value={ctRating} type="single">
          <SelectTrigger id="ctRating" class="w-full"></SelectTrigger>
          <SelectContent>
            <SelectItem value="Fuse32A">Fuse32A</SelectItem>
            <SelectItem value="Fuse63A">Fuse63A</SelectItem>
            <SelectItem value="CT 150/5">CT 150/5</SelectItem>
            <SelectItem value="CT 200/5">CT 200/5</SelectItem>
            <SelectItem value="CT 300/5">CT 300/5</SelectItem>
            <SelectItem value="CT 400/5">CT 400/5</SelectItem>
            <SelectItem value="CT 500/5">CT 500/5</SelectItem>
            <SelectItem value="CT 600/5">CT 600/5</SelectItem>
            <SelectItem value="CT 800/5">CT 800/5</SelectItem>
            <SelectItem value="CT 1000/5">CT 1000/5</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <Button class="mt-7" onclick={generateQuote}>Generate Quote</Button>
    </CardContent>
  </Card>
</div>

{#if forecastResult}
  <div class="mt-8">
    <h2 class="text-xl font-bold">PPA Projection</h2>
    <Table>
      <TableHead>
        <TableRow>
          <TableCell>System Size (kWp)</TableCell>
          <TableCell>No. of Panels</TableCell>
        </TableRow>
      </TableHead>
      <TableBody>
        {#each ppaProjection as row}
          <TableRow>
            <TableCell>{row.system_size}</TableCell>
            <TableCell>{row.no_of_panels}</TableCell>
          </TableRow>
        {/each}
      </TableBody>
    </Table>
  </div>

  <div class="mt-8">
    <h2 class="text-xl font-bold">Instalment Projection</h2>
    <Table>
      <TableHead>
        <TableRow>
          <TableCell>System Size (kWp)</TableCell>
          <TableCell>No. of Panels</TableCell>
        </TableRow>
      </TableHead>
      <TableBody>
        {#each instalmentProjection as row}
          <TableRow>
            <TableCell>{row.system_size}</TableCell>
            <TableCell>{row.no_of_panels}</TableCell>
          </TableRow>
        {/each}
      </TableBody>
    </Table>
  </div>

  <!-- <div class="mt-8">
    <h2 class="text-xl font-bold">Peak Sun Hours</h2>
    <LineChart data={peakSunHoursData} />
  </div> -->
{/if}