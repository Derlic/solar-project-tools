<script lang="ts">
  import { Card, CardContent, CardHeader, CardTitle } from '$lib/components/ui/card';
  import { Input } from '$lib/components/ui/input';
  import { Label } from '$lib/components/ui/label';
  import { Button } from '$lib/components/ui/button';
  import { Select, SelectContent, SelectItem, SelectTrigger} from '$lib/components/ui/select'
	import { Table, TableHeader, TableBody, TableRow, TableCell, TableHead } from '$lib/components/ui/table'
	import { round, multiply, add, subtract, mean, sum, pow } from "mathjs";
	import { formatNumber } from '$lib/utils';

	// all variables needed for the calculations
	// abbreviation list
	/*
	proposed solar capacity (DC) -> pscdc
	peak sun hours -> peakSun
	solar panel degradation per year -> degradationPercentage  
	Suruhanjaya Tenaga Operational Cost	-> stOpex 
	Customer -> cust
	Capital Expenditure -> capex
	*/
	// general parameters
	let pscdc = $state(99.40) // kWp
	let peakSun = $state(3.6); // hours
	let degradationPercentage = $state(0.4); // %
	let projectedYears = $state(21);
	let kwtbbRate = $state(1.6); // %
	let rooftopCare = $state(5200); // RM/year

	// tnb tariffs and charges
	let annualTariff = $state(1.36); // %
	let generalEnergyCharge = $state(0.2703); // RM/kwh
	let capacityCharge = $state(0.0883); // RM/kwh
	let networkCharge = $state(0.1482); // RM/kWh
	let totalTNBCharge = $derived(generalEnergyCharge + capacityCharge + networkCharge); // RM/kWh
	let retailCharge = $state(240); // RM/month
	let afaRate = $state(0.03); // RM/kWh	

	// stopex
	let stFee = $state(10100); //RM/year
	let chargeMan = $state(14400); //RM/year
	let vistingEngineer = $state(6000); //RM/year
	let stOpex = $derived(stFee + chargeMan + vistingEngineer); // RM/year

	// costing 
	let custCapex = $state(218680) // RM

	// tax & allowances
	let itaPercentage = $state(24); // %
	let taxSavingsFromITA = $derived(custCapex * itaPercentage / 100); // %
	let capexAllowanceClaimSchedule = $state([34, 14, 14, 14, 14, 10]); // %
	let capexAllowanceSum = $derived(capexAllowanceClaimSchedule.reduce((sum, value) => sum + value, 0));

	//extra variables to calculate roi percentages (under total row), not user input
	let lastROI = 0; // RM
	let lastROIwithTaxIncentive = 0; // RM

	// capex allowance schedule
	function addYear() {
		if (capexAllowanceClaimSchedule.length < projectedYears) {
			capexAllowanceClaimSchedule.push(0);
		}
	}

	function removeYear() {
		if (capexAllowanceClaimSchedule.length > 0) {
			capexAllowanceClaimSchedule.pop();
		}
	}

	// calculations, all used in projectionTable function to generate tableData---
	function getDegradation(year: number) {
		return Math.pow(1 - degradationPercentage / 100, year);
	}

	function getSolarGeneration(year: number) {
		return pscdc * peakSun * 365 * getDegradation(year);
	}

	function getTnbTotalCharge(year: number, solarGen: number) {
		return solarGen * totalTNBCharge * (1 + annualTariff / 100)**(year - 1);
	}

	function getAfaCharge(solarGen: number) {
		return solarGen * afaRate;
	}

	function getKwtbbCharge(tnbGeneral: number) {
		return tnbGeneral * (kwtbbRate / 100);
	}

	function getAnnualSaving(
		tnbGeneral: number,
		tnbRetail: number,
		afa: number,
		kwtbb: number,
		opex: number
	) {
		return tnbGeneral + tnbRetail + afa + kwtbb - opex;
	}

	function getROI(prevROI: number, annualSaving: number) {
		return prevROI + annualSaving;
	}

	function getROIWithTax(roi: number, ita: number, ca: number) {
		return roi + ita + ca;
	}

	function generateProjectionTable() {
		let rows = [];
		
		rows.push({
			year: 0,
			solar: 0,
			tnb: 0,
			retail: 0,
			afa:  0,
			kwtbb: 0,
			opex:  0,
			saving: 0,
			roi: -1 * custCapex,
			ita: taxSavingsFromITA,
			ca: (capexAllowanceClaimSchedule[0]  / 100 * taxSavingsFromITA).toFixed(2),
			roiWithTax: (-1 * custCapex + taxSavingsFromITA + capexAllowanceClaimSchedule[0]  / 100 * taxSavingsFromITA).toFixed(2),
			rooftopCare: 0
		});

		let roi = -1 * custCapex;
		let roiWithTax = (-1 * custCapex + taxSavingsFromITA + capexAllowanceClaimSchedule[0]  / 100 * taxSavingsFromITA);

		for (let year = 0; year <= projectedYears - 1; year++) {
			const solarGen = getSolarGeneration(year);
			const tnbTotalCharge = getTnbTotalCharge(year, solarGen);
			const tnbRetail = retailCharge;
			const afa = getAfaCharge(solarGen);
			const kwtbb = getKwtbbCharge(tnbTotalCharge);
			const opex = stOpex;
			const annualSaving = getAnnualSaving(tnbTotalCharge, tnbRetail, afa, kwtbb, opex);
			const ca = capexAllowanceClaimSchedule[year + 1] > 0
				? capexAllowanceClaimSchedule[year + 1] / 100 * taxSavingsFromITA
				: 0
				roi = getROI(roi, annualSaving);
			lastROI = roi;
			roiWithTax = getROIWithTax(roiWithTax, annualSaving, ca);
			lastROIwithTaxIncentive = roiWithTax;


			rows.push({
				year: year + 1,
				solar: solarGen,
				tnb: tnbTotalCharge,
				retail: tnbRetail,
				afa: afa,
				kwtbb: kwtbb,
				opex: opex,
				saving: annualSaving,
				roi: roi,
				ita: 0,
				ca: ca,
				roiWithTax: roiWithTax,
				rooftopCare: rooftopCare
			});
		}
		return rows;
	}

  let tableData = $derived.by(() => generateProjectionTable());

	let totals = $derived({
		year: "Total",
		solar: tableData.reduce((sum, row) => sum + parseFloat(String(row.solar)), 0),
		tnb: tableData.reduce((sum, row) => sum + parseFloat(String(row.tnb)), 0),
		retail: tableData.reduce((sum, row) => sum + parseFloat(String(row.retail)), 0),
		afa: tableData.reduce((sum, row) => sum + parseFloat(String(row.afa)), 0),
		kwtbb: tableData.reduce((sum, row) => sum + parseFloat(String(row.kwtbb)), 0),
		opex: tableData.reduce((sum, row) => sum + parseFloat(String(row.opex)), 0),
		saving: tableData.reduce((sum, row) => sum + parseFloat(String(row.saving)), 0),
		roi: ((lastROI/custCapex)/projectedYears) * 100,
		ita: tableData.reduce((sum, row) => sum + parseFloat(String(row.ita)), 0),
		ca: tableData.reduce((sum, row) => sum + parseFloat(String(row.ca)), 0),
		roiWithTax: ((lastROIwithTaxIncentive/custCapex)/projectedYears) * 100, 
		rooftopCare: tableData.reduce((sum, row) => sum + parseFloat(String(row.rooftopCare)), 0)
	});

  function exportToCSV() {
    const headers = [
      "Year",
      "Solar Energy Generation (kWh)",
      "TNB General Energy + Capacity + Network Charge (RM)",
      "TNB Retail Charge (RM)",
      "AFA Charge (RM)",
      "KWTBB Charge (RM)",
      "Suruhanjaya Tenaga OPEX (RM)",
      "Annual Saving (MYR)",
      "ROI (MYR)",
      "Tax Savings from ITA (MYR)",
      "Tax Savings from CA (MYR)",
      "ROI with Tax Incentive (RM)",
      "Rooftop Care+ (Optional)"
    ];
    let csv = headers.join(",") + "\n";
    csv += tableData
      .map(
        (row) =>
          [
            row.year,
            row.solar,
            row.tnb,
            row.retail,
            row.afa,
            row.kwtbb,
            row.opex,
            row.saving,
            row.roi,
            row.ita,
            row.ca,
            row.roiWithTax,
            row.rooftopCare
          ].join(",")
      )
      .join("\n");
    csv +=
      "\n" +
      [
        totals.year,
        totals.solar,
        totals.tnb,
        totals.retail,
        totals.afa,
        totals.kwtbb,
        totals.opex,
        totals.saving,
        totals.roi,
        totals.ita,
        totals.ca,
        totals.roiWithTax,
        totals.rooftopCare
      ].join(",");

    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "projection.csv";
    a.click();
    URL.revokeObjectURL(url);
  }
</script>

<h1 class="text-4xl font-bold mb-6 mt-7 text-center">Instalment Projection</h1>

<div class="grid grid-cols-1">
	<div class="grid md:grid-cols-2 md:gap-4 mb-10">
	<div>
		<Card class="rounded-md mb-4 glass-card">
			<CardHeader class="text-2xl font-bold">General Parameters</CardHeader>
			<CardContent>
				<div class="mb-4">
					<Label for="pscdc">Proposed Solar Capacity (kWp)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="number" class="w-full" bind:value={pscdc}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="peakSunHours">Peak Sun Hours</Label>
					<div class="flex gap-1 mt-2">
						<Input id="peakSunHours" type="number" class="w-full" bind:value={peakSun}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="systemDegradationPerYear">System Degradation Per Year (%)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="systemDegradationPerYear" type="number" class="w-full" bind:value={degradationPercentage}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="projectedYears">Projected Years</Label>
					<div class="flex gap-1 mt-2">
						<Input id="projectedYears" type="number" class="w-full" bind:value={projectedYears}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="kwtbb">KWTBB Charge (%)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="kwtbb" type="number" class="w-full" bind:value={kwtbbRate}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="rooftopCare">Rooftop Care+ (RM/year)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="rooftopCare" type="number" class="w-full" bind:value={rooftopCare}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
			</CardContent>
		</Card>

		<Card class="rounded-md mb-4 glass-card">
			<CardHeader class="text-2xl font-bold">TNB Tariff & Charges</CardHeader>
			<CardContent>
				<div class="mb-4">
					<Label for="annualTariff">Annual Tariff (%)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="annualTariff" type="number" class="w-full" bind:value={annualTariff}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="tnbGeneralEnergyCharge">General Energy Charge (RM/kWh)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="tnbGeneralEnergyCharge" type="number" class="w-full" bind:value={generalEnergyCharge}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="capacityCharge">Capacity Charge (RM/kWh)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capacityCharge" type="number" class="w-full" bind:value={capacityCharge}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="networkCharge">Network Charge (RM/kWh)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="networkCharge" type="number" class="w-full" bind:value={networkCharge}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="retailCharge">Retail Charge (RM/month)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="retailCharge" type="number" class="w-full" bind:value={retailCharge}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="afa">AFA Charges (RM/kWh)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="afa" type="number" class="w-full" bind:value={afaRate}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="flex flex-col gap-2">
					<Button class="w-full whitespace-normal py-6 md:p-0 md:w-auto">Add Additional Tariff/Hours</Button>
					<Button class="w-full whitespace-normal py-6 md:p-0 md:w-auto">Remove Last Tariff/Hours</Button>
				</div>
			</CardContent>
		</Card>
	
		<Card class="rounded-md mb-4 glass-card">
			<CardHeader class="text-2xl font-bold">Suruhanjaya Tenaga Operational Cost</CardHeader>
			<CardContent>
				<div class="mb-4">
					<Label for="stFee">Fee (RM)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="stFee" type="number" class="w-full" bind:value={stFee}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="chargeMan">Chargeman (RM)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="chargeMan" type="number" class="w-full" bind:value={chargeMan}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label for="visitingEngineer">Visting Engineer (RM)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="visitingEngineer" type="number" class="w-full" bind:value={vistingEngineer}/>
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
			</CardContent>
		</Card>

		<Card class="rounded-md mb-4 glass-card">
			<CardHeader class="text-2xl font-bold">Offtake & Fees</CardHeader>
			<CardContent>
				<div class="mb-4">
					<Label>PPA Tariff (RM/kWh)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label>Target Savings (%)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label>SARE Charges (RM/kWh)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label>ST Standby Charges (RM/kWh/month)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label>Cost Of Tokenization (%)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label>Management Fee Rate (%)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
			</CardContent>
		</Card>
	</div>

	<div>
		<Card class="rounded-md mb-4 glass-card">
			<CardHeader class="text-2xl font-bold">Tax & Allowances</CardHeader>
			<CardContent>
				<div class="mb-4">
					<Label for="ita">ITA Percentage (%)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="ita" type="text" class="w-full" bind:value={itaPercentage} />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label>Capex Allowance Schedule</Label>
					<div class="flex flex-col gap-2 mt-2">
						<!-- Display the schedule -->
						{#each capexAllowanceClaimSchedule as percentage, index}
							<div class="flex items-center gap-2">
								<span>Year {index + 1}:</span>
								<Input
									type="number"
									class="w-full"
									bind:value={capexAllowanceClaimSchedule[index]}
									min="0"
									max="100"
								/>
								<span>%</span>
							</div>
						{/each}
					</div>
				</div>

				{#if capexAllowanceSum !== 100}
					<div class="text-red-500 font-bold mt-2">
						Warning: The total Capex Allowance Schedule must equal 100%. Current total: {capexAllowanceSum}%
					</div>
    		{/if}

				<div class="flex gap-2 mt-4">
					<Button onclick={addYear}>Add Year</Button>
					<Button variant="outline" onclick={removeYear}>Remove Last Year</Button>
				</div>
			</CardContent>
		</Card>
			
		<Card class="rounded-md mb-4 glass-card">
			<CardHeader class="text-2xl font-bold">Costing</CardHeader>
			<CardContent>
				<div class="mb-4">
					<Label for="custCapex">Customer Capital Expenditure</Label>
					<div class="flex gap-1 mt-2">
						<Input id="custCapex" type="number" class="w-full" bind:value={custCapex} />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
			</CardContent>
		</Card>

		<Card class="rounded-md mb-4 glass-card">
			<CardHeader class="text-2xl font-bold">Costing & Layout</CardHeader>
			<CardContent>
				<div class="mb-4">
					<Label>Cost Per kWp (RM)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label>Price Per kWp (RM)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-3 space-y-1">
					<Label >Total Cost (RM) : </Label>
					<Label>Total Capex (RM) : </Label>
					<Label>Delta (RM) : </Label>
					<Label>Profit Margin (%) :</Label>
				</div>
				<div class="mb-4">
					<Label>Panel Output (W/panel)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<Label class="mb-3">Number of Panels : </Label>
				<div class="mb-4">
					<Label>No. Of Meters</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
			</CardContent>
		</Card>

		<Card class="rounded-md mb-4 glass-card">
			<CardHeader class="text-2xl font-bold">Financial Assumptions</CardHeader>
			<CardContent>
				<div class="mb-4">
					<Label>TNB Tariff Annual Increase (%)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label>Discount Rate (%)</Label>
					<div class="flex gap-1 my-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
					<Label>Markup (%) : </Label>
				</div>
			</CardContent>
		</Card>

		<Card class="rounded-md glass-card">
			<CardHeader class="text-2xl font-bold">ESG</CardHeader>
			<CardContent>
				<div class="mb-4">
					<Label>Grid Emission Factor (kgCO2/kWh)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
				<div class="mb-4">
					<Label>Tree CO2 Absorption (kgCO2/tree/year)</Label>
					<div class="flex gap-1 mt-2">
						<Input id="capex" type="text" class="w-full" />
						<Button variant="outline">-</Button>
						<Button variant="outline">+</Button>
					</div>
				</div>
			</CardContent>
		</Card>
	</div>
	</div>
	<div class="overflow-x-auto mb-4">
		<Table>
			<TableHeader>
				<TableRow>
					<TableHead>Year</TableHead>
					<TableHead>
						Solar Energy Generation<br />
						<span class="text-xs font-normal">(Non-Domestic Low Voltage General Tariff) (kWh)</span>
					</TableHead>
					<TableHead>
						TNB General Energy +<br />
						Capacity + Network Charge<br />
						<span class="text-xs font-normal">@ RM0.5068/kWh (A)</span>
					</TableHead>
					<TableHead>
						TNB Retail Charge<br />
						<span class="text-xs font-normal">@ RM20/month (B)</span>
					</TableHead>
					<TableHead>
						AFA Charge<br />
						<span class="text-xs font-normal">@ RM0.03/kWh (C)</span>
					</TableHead>
					<TableHead>
						KWTBB Charge<br />
						<span class="text-xs font-normal">@ 1.6% MYR (D)</span>
					</TableHead>
					<TableHead>
						Suruhanjaya Tenaga OPEX<br />
						<span class="text-xs font-normal">(E)</span>
					</TableHead>
					<TableHead class="">
						Annual Saving (MYR)<br />
						<span class="text-xs font-normal">(A+B+C+D-E)</span>
					</TableHead>
					<TableHead >ROI (MYR)</TableHead>
					<TableHead >Tax Savings from ITA (MYR)</TableHead>
					<TableHead >Tax Savings from CA (MYR)</TableHead>
					<TableHead >ROI with Tax Incentive (RM)</TableHead>
					<TableHead >Rooftop Care+<br /><span class="text-xs font-normal">(Optional)</span></TableHead>
				</TableRow>
			</TableHeader>
			<TableBody>
				{#each tableData as row}
					<TableRow>
						<TableCell>{row.year}</TableCell>
						<TableCell>{formatNumber(row.solar)}</TableCell>
						<TableCell>{formatNumber(row.tnb)}</TableCell>
						<TableCell>{formatNumber(row.retail)}</TableCell>
						<TableCell>{formatNumber(row.afa)}</TableCell>
						<TableCell>{formatNumber(row.kwtbb)}</TableCell>
						<TableCell class="">{formatNumber(row.opex)}</TableCell>
						<TableCell class= "">{formatNumber(row.saving)}</TableCell>
						<TableCell class="">{formatNumber(row.roi)}</TableCell>
						<TableCell class="">{formatNumber(row.ita)}</TableCell>
						<TableCell class="">{formatNumber(row.ca)}</TableCell>
						<TableCell class="">{formatNumber(row.roiWithTax)}</TableCell>
						<TableCell class= "">{formatNumber(row.rooftopCare)}</TableCell>
					</TableRow>
				{/each}
				<!-- Totals row -->
				<TableRow class="font-bold">
					<TableCell>Total</TableCell>
					<TableCell>{formatNumber(totals.solar)}</TableCell>
					<TableCell>{formatNumber(totals.tnb)}</TableCell>
					<TableCell>{formatNumber(totals.retail)}</TableCell>
					<TableCell>{formatNumber(totals.afa)}</TableCell>
					<TableCell>{formatNumber(totals.kwtbb)}</TableCell>
					<TableCell class="">{formatNumber(totals.opex)}</TableCell>
					<TableCell class="">{formatNumber(totals.saving)}</TableCell>
					<TableCell>{formatNumber(totals.roi)}%</TableCell>
					<TableCell class="">{formatNumber(totals.ita)}</TableCell>
					<TableCell class="">{formatNumber(totals.ca)}</TableCell>
					<TableCell class="">{formatNumber(totals.roiWithTax)}%</TableCell>
					<TableCell class= "">{formatNumber(totals.rooftopCare)}</TableCell>
				</TableRow>
			</TableBody>
		</Table>
	</div>
</div>

<Button onclick={exportToCSV} variant="outline">Export as CSV</Button>