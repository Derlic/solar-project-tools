<script lang="ts">
  import { Card, CardContent, CardHeader, CardTitle } from '$lib/components/ui/card';
  import { Input } from '$lib/components/ui/input';
  import { Label } from '$lib/components/ui/label';
  import { Button } from '$lib/components/ui/button';
  import { Select, SelectContent, SelectItem, SelectTrigger } from '$lib/components/ui/select';
  import * as Chart from '$lib/components/ui/chart';
  import {LineChart} from "layerchart"
  import * as ChartContainer from '$lib/components/ui/chart/chart-container.svelte';
  import {pmt} from "financial";
  import { formatRM } from "$lib/utils";

  let ctRating = "100/5";

  const chartData = [
    { month: 0, capex: 100000, rooftop: 80000 },
    { month: 10, capex: 85000, rooftop: 67000 },
    { month: 20, capex: 70000, rooftop: 54000 },
    { month: 30, capex: 55000, rooftop: 41000 },
    { month: 40, capex: 40000, rooftop: 28000 },
    { month: 50, capex: 25000, rooftop: 15000 },
    { month: 60, capex: 0, rooftop: 0 }
  ];

  // calculations
  let paymentType = $state("down-payment");
  
  let pscdc = $state(0);
  let pricePerKwp = $state(0);
  let costPerKwp = $state(0);
  
  let custCapex = $derived(pscdc * pricePerKwp);
  let custDpPercentage =  $state(0);
  let custDpDecimal = $derived(custDpPercentage / 100);
  let custIPercentage =  $state(0);
  let custIDecimal = $derived(custIPercentage / 100);
  let custLoanTerm =  $state(0);

  let custDp =  $derived(custCapex * custDpDecimal);
  let custMonthlyPmt = $derived(
    (custCapex-custDp) > 0 && custLoanTerm > 0 
      ? -pmt(custIDecimal/12, custLoanTerm, (custCapex-custDp))
      : 0
  );
  let custCapexI =  $derived(
    custMonthlyPmt > 0
      ? custMonthlyPmt * 36 + custDp
      : 0
  );
  let custIPmt =  $derived(
    custCapexI > 0 
    ? custCapexI - custCapex
    : 0
  );
  
  let rftCapex = $derived(pscdc * costPerKwp);
  let rftIPercentage = $state(0);
  let rftIDecimal = $derived(rftIPercentage / 100);
  let rftLoanTerm = $state(0);

  let rftDp =  $derived(custDp);
  let rftMonthlyPmt = $derived(
    (rftCapex-rftDp) > 0 && rftLoanTerm > 0 
      ? -pmt(rftIDecimal/12, rftLoanTerm, (rftCapex-rftDp))
      : 0
  );
  let rftCapexI =  $derived(
    rftMonthlyPmt > 0
      ? rftMonthlyPmt * 36 + rftDp
      : 0
  );
  let rftIPmt =  $derived(
    rftCapexI > 0 
    ? rftCapexI - rftCapex
    : 0
  );

  let profit = $derived(
    custCapex > 0 && rftCapex > 0
    ? custCapex - rftCapex
    : 0
  );
  let profitI = $derived(
    custCapexI > 0 && rftCapexI > 0
    ? custCapexI - rftCapexI
    : 0
  );

  let profitMargin = $derived(
    paymentType === "down-payment" && custCapexI > 0 && rftCapexI > 0
      ? (custCapexI - rftCapexI) * 100 / custCapexI
      : paymentType === "outright-purchase" && custCapex > 0 && custCapex > 0
        ? (custCapex - rftCapex) * 100 / custCapex
        : 0
  );
</script>

<h1 class="text-4xl font-bold mb-6 mt-7 text-center color-title">Instalment Calculator</h1>

<div class="grid grid-cols-1">
  <div class="mb-4">
    <Select bind:value={paymentType} type="single">
      <SelectTrigger class="w-full glass-card " />
      <SelectContent>
        <SelectItem class="color-subtitle" value="outright-purchase">Outright Purchase</SelectItem>
        <SelectItem class="color-subtitle" value="down-payment">Down Payment</SelectItem>
      </SelectContent>
    </Select>
  </div>

  <Card class="rounded-md mb-4 glass-card">
    <CardContent>
      <div class="mb-4">
        <Label class="color-subtitle" for="pscdc">Proposed Solar Capacity in DC (kWp)</Label>
        <div class="flex gap-1 mt-2">
          <Input id="pscdc" type="text" class="w-full" bind:value={pscdc}/>
          <Button variant="outline">-</Button>
          <Button variant="outline">+</Button>
        </div>
      </div>
      <div class="mb-4">
        <Label class="color-subtitle" for="pricePerKwp">Price per kWp (MYR)</Label>
        <div class="flex gap-1 mt-2">
          <Input id="pricePerKwp" type="text" class="w-full" bind:value={pricePerKwp}/>
          <Button variant="outline">-</Button>
          <Button variant="outline">+</Button>
        </div>
      </div>
      <div class="mb-4">
        <Label class="color-subtitle" for="costPerKwp">Cost per kWp (MYR)</Label>
        <div class="flex gap-1 mt-2">
          <Input id="costPerKwp" type="text" class="w-full" bind:value={costPerKwp}/>
          <Button variant="outline">-</Button>
          <Button variant="outline">+</Button>
        </div>
      </div>
    </CardContent>
  </Card>

  <div class="grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-6">
    <Card class="rounded-md glass-card ">
      <CardHeader>
        <CardTitle class="font-bold text-2xl color-title">Customer Section</CardTitle>
      </CardHeader>
      <CardContent>
        <div class="mb-4">
          <Label class="color-subtitle" for="custCapex">Capex (MYR)</Label>
          <div class="flex gap-1 mt-2">
            <Input id="custCapex" type="text" class="w-full" value={custCapex.toFixed(2)} readonly/>
            <Button variant="outline">-</Button>
            <Button variant="outline">+</Button>
          </div>
        </div>
      {#if paymentType==="down-payment"}
        <div class="mb-4">
          <Label class="color-subtitle" for="custDp">Down Payment (%)</Label>
          <div class="flex gap-1 mt-2">
            <Input id="custDp" type="text" class="w-full" bind:value={custDpPercentage}/>
            <Button variant="outline">-</Button>
            <Button variant="outline">+</Button>
          </div>
        </div> 
        <div class="mb-4">
          <Label class="color-subtitle" for="custI">Interest Rate (%)</Label>
          <div class="flex gap-1 mt-2">
            <Input id="custI" type="text" class="w-full" bind:value={custIPercentage}/>
            <Button variant="outline">-</Button>
            <Button variant="outline">+</Button>
          </div>
        </div>
        <div class="mb-4">
          <Label class="color-subtitle" for="custLoanTerm">Loan Term (Months)</Label>
          <div class="flex gap-1 mt-2">
            <Input id="custLoanTerm" type="text" class="w-full" bind:value={custLoanTerm}/>
            <Button variant="outline">-</Button>
            <Button variant="outline">+</Button>
          </div>
        </div>

        <div class="mt-8 text-center">
            <div class="mb-6">
                <div class="color-subtitle text-base font-semibold">Customer Capex With Interest</div>
                <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(custCapexI)}</div>
            </div>
            <div class="mb-6">
                <div class="color-subtitle  text-base font-semibold">Customer Interest Payment</div>
                <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(custIPmt)}</div>
            </div>
            <div class="mb-6">
                <div class="color-subtitle text-base font-semibold">Customer Down Payment</div>
                <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(custDp)}</div>
            </div>
            <div class="mb-6">
                <div class="color-subtitle text-base font-semibold">Customer Monthly Payment</div>
                <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(custMonthlyPmt)}</div>
            </div>
        </div>
      {/if}
      </CardContent>
    </Card>
    
      <Card class="rounded-md glass-card">
          <CardHeader>
              <CardTitle class="color-title font-bold text-2xl whitespace-nowrap">Rooftop Energy Section</CardTitle>
          </CardHeader>
          <CardContent>
                      <div class="mb-4">
          <Label class="color-subtitle" for="rftCapex">Capex (MYR)</Label>
        <div class="flex gap-1 mt-2">
            <Input id="rftCapex" type="text" class="w-full" value={custCapex.toFixed(2)} readonly/>
            <Button variant="outline">-</Button>
            <Button variant="outline">+</Button>
          </div>
        </div>
      {#if paymentType==="down-payment"}
        <div class="mb-4">
          <Label class="color-subtitle" for="rftDp">Down Payment (MYR)</Label>
          <div class="flex gap-1 mt-2">
            <Input id="rftDp" type="text" class="w-full" bind:value={custDp}/>
            <Button variant="outline">-</Button>
            <Button variant="outline">+</Button>
          </div>
        </div>
              <div class="mb-4">
                  <Label  class="color-subtitle" for="rftI">Interest Rate (%)</Label>
                  <div class="flex gap-1 mt-2">
                  <Input id="rftI" type="text" class="w-full" bind:value={rftIPercentage}/>
                  <Button variant="outline">-</Button>
                  <Button variant="outline">+</Button>
                  </div>
              </div>
              <div class="mb-4">
                  <Label class="color-subtitle" for="rftLoanTerm">Loan Term (Months)</Label>
                  <div class="flex gap-1 mt-2">
                  <Input id="rftLoanTerm" type="text" class="w-full" bind:value={rftLoanTerm}/>
                  <Button variant="outline">-</Button>
                  <Button variant="outline">+</Button>
                  </div>
              </div>
        {/if}
              <div class="mt-8 text-center">
                {#if paymentType==="down-payment"}
                  <div class="mb-6">
                      <div class="color-subtitle text-base font-semibold">Rooftop Capex With Interest (MYR)</div>
                      <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(rftCapexI)}</div>
                  </div>
                  <div class="mb-6">
                      <div class="color-subtitle text-base font-semibold">Rooftop Interest Payment (MYR)</div>
                      <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(rftIPmt)}</div>
                  </div>
                  <div class="mb-6">
                      <div class="color-subtitle text-base font-semibold">Rooftop Monthly Payment</div>
                      <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(rftMonthlyPmt)}</div>
                  </div>
                  <div class="mb-6">
                      <div class="color-subtitle text-base font-semibold">Profit Without Interest</div>
                      <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(profit)}</div>
                  </div>
                  <div class="mb-6">
                      <div class="color-subtitle text-base font-semibold">Profit After Interest</div>
                      <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(profitI)}</div>
                  </div>
                {/if}
                {#if paymentType==="outright-purchase"}
                  <div class="mb-6">
                    <div class="color-subtitle text-base font-semibold">Profit</div>
                    <div class="color-number text-2xl font-semibold mt-1 mb-4">{formatRM(profit)}</div>
                  </div>
                {/if}
                  <div class="mb-6">
                      <div class="color-subtitle text-base font-semibold">Profit Margin (%)</div>
                      <div class="color-number text-2xl font-semibold mt-1 mb-4">{profitMargin.toFixed(2)}</div>
                  </div>
              </div>
          </CardContent>
      </Card>
  </div>
  
  <!-- <ChartContainer>
      <LineChart
    data={chartData}
    x="month"
    y={["capex", "rooftop"]}
  />
  </ChartContainer> -->

   
</div>


