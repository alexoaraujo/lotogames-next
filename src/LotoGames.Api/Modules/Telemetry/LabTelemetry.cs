using System.Diagnostics;
using System.Diagnostics.Metrics;
using Microsoft.AspNetCore.Routing;
using OpenTelemetry;
using OpenTelemetry.Metrics;
using OpenTelemetry.Trace;
using OpenTelemetry.Resources;
using OpenTelemetry.Exporter;
namespace LotoGames.Api.Modules.Telemetry;
public static class LabTelemetry
{
    public const string Name="LotoGames.Lab";
    private static readonly ActivitySource Source=new(Name);
    private static readonly Meter Meter=new(Name);
    private static readonly Counter<long> Requests=Meter.CreateCounter<long>("loto.lab.requests");
    private static readonly Histogram<double> Duration=Meter.CreateHistogram<double>("loto.lab.duration","ms");
    public static void Configure(IServiceCollection services)
    {
        var endpoint=Environment.GetEnvironmentVariable("LOTO_OTLP_ENDPOINT");
        if(string.IsNullOrWhiteSpace(endpoint))return; // Explicit opt-in, no default export.
        if(!Uri.TryCreate(endpoint,UriKind.Absolute,out var uri)||!uri.IsLoopback||uri.Scheme is not ("http" or "https")||!string.IsNullOrEmpty(uri.UserInfo))throw new InvalidOperationException("Local OTLP collector required");
        services.AddOpenTelemetry().ConfigureResource(r=>r.AddService(Name))
            .WithTracing(t=>t.AddSource(Name).AddOtlpExporter(o=>{o.Endpoint=uri;o.Protocol=OtlpExportProtocol.Grpc;}))
            .WithMetrics(m=>m.AddMeter(Name).AddOtlpExporter(o=>{o.Endpoint=uri;o.Protocol=OtlpExportProtocol.Grpc;}));
    }
    public static async Task Observe(HttpContext context,RequestDelegate next)
    {
        var route=(context.GetEndpoint() as RouteEndpoint)?.RoutePattern.RawText??"unmatched";
        var start=Stopwatch.GetTimestamp();var status=500;
        using var activity=Source.StartActivity("lab.request",ActivityKind.Internal);
        activity?.SetTag("http.route",route);activity?.SetTag("http.request.method",context.Request.Method);
        try{await next(context);status=context.Response.StatusCode;}finally{
            activity?.SetTag("http.response.status_code",status);
            if(status>=500)activity?.SetStatus(ActivityStatusCode.Error);
            TagList tags=new(){ {"http.route",route},{"http.response.status_code",status} };
            Requests.Add(1,tags);Duration.Record(Stopwatch.GetElapsedTime(start).TotalMilliseconds,tags);
        }
    }
}
